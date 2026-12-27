import json
import logging
import os
import re
import urllib.error
import urllib.request

from django.db.models import Q

from .models import (
    Agent,
    FooterService,
    InquiryTypeOption,
    Neighborhood,
    Property,
    SiteStat,
    Testimonial,
)
from .serializers import AgentSerializer, PropertyListSerializer
from .services import get_site_settings

logger = logging.getLogger(__name__)


GREETING_WORDS = {
    'hi', 'hello', 'hey', 'hii', 'helo', 'hola', 'good morning', 'good afternoon',
    'good evening', 'greetings', 'thanks', 'thank you', 'ok', 'okay', 'bye', 'goodbye',
}

OFF_TOPIC_PATTERNS = [
    r'\b(weather|forecast|temperature|rain|humidity|climate)\b',
    r'\b(joke|riddle|poem|poetry|story|song|lyrics|meme|roast)\b',
    r'\b(president|prime minister|politician|election|parliament|senate|minister|governor|mayor)\b',
    r'\b(cricket|football|soccer|basketball|tennis|ipl|fifa|world cup|nba|nfl|match score)\b',
    r'\b(movie|film|actor|actress|celebrity|netflix|anime|manga|music|singer)\b',
    r'\b(recipe|cook|cooking|pasta|pizza|biryani|calories|diet|workout|gym)\b',
    r'\b(python|javascript|typescript|java|c\+\+|react|django|html|css|sql|algorithm|leetcode|code|coding|program|debug)\b',
    r'\b(homework|essay|thesis|translate|translation|grammar|synonym|antonym)\b',
    r'\b(capital of|population of|history of|who invented|who discovered|who won|when was born|quantum|physics|chemistry|biology|math|calculus|algebra)\b',
    r'\b(bitcoin|crypto|ethereum|stock market|forex|trading)\b',
    r'\b(medical|medicine|doctor|hospital|symptom|disease|fever)\b',
    r'^\s*\d+\s*[\+\-\*/\^]\s*\d+\s*\??\s*$',
    r'\bwhat is \d+\s*[\+\-\*/x]\s*\d+\b',
]

PROJECT_KEYWORDS = {
    'property', 'properties', 'home', 'homes', 'house', 'houses', 'villa', 'villas',
    'apartment', 'apartments', 'flat', 'flats', 'loft', 'lofts', 'penthouse', 'penthouses',
    'cabin', 'retreat', 'commercial', 'office', 'retail', 'space', 'real estate', 'estate',
    'listing', 'listings', 'rent', 'rental', 'rentals', 'lease', 'buy', 'buying', 'purchase',
    'sell', 'selling', 'sale', 'for sale', 'for rent', 'sold', 'book', 'booking', 'reserve',
    'reservation', 'tour', 'visit', 'viewing', 'schedule', 'appointment', 'inquiry', 'inquire',
    'enquire', 'enquiry', 'agent', 'agents', 'broker', 'realtor', 'consultant', 'specialist',
    'price', 'prices', 'pricing', 'budget', 'cost', 'cheap', 'cheapest', 'affordable',
    'expensive', 'luxury', 'under', 'below', 'above', 'between', 'bed', 'beds', 'bedroom',
    'bedrooms', 'bhk', 'bath', 'baths', 'bathroom', 'bathrooms', 'sqft', 'square feet', 'area',
    'neighborhood', 'neighborhoods', 'location', 'locations', 'city', 'cities', 'address',
    'featured', 'available', 'availability', 'status', 'testimonial', 'testimonials', 'review',
    'reviews', 'rating', 'ratings', 'feedback', 'contact', 'phone', 'mobile', 'email', 'mail',
    'sms', 'whatsapp', 'hours', 'service', 'services', 'management', 'consultation',
    'market analysis', 'privacy', 'terms', 'cookie', 'cookies', 'policy', 'policies', 'legal',
    'stat', 'stats', 'statistics', 'experience', 'clients', 'nelo', 'register', 'registration',
    'account', 'login', 'sign in', 'sign up', 'update', 'updates', 'notification',
    'notifications', 'project', 'website', 'site', 'portal', 'show all', 'all properties',
    'find', 'search', 'list', 'details', 'detail', 'compare', 'help', 'options', 'option',
}


def _collect_project_terms():
    """Collect dynamic entity names from the live database so searches stay in scope."""
    terms = set(PROJECT_KEYWORDS)
    for prop in Property.objects.only('title', 'city', 'address', 'property_type'):
        terms.add(prop.city.lower())
        terms.add(prop.property_type.lower())
        for token in re.findall(r'[a-z]{3,}', prop.title.lower()):
            terms.add(token)
        for token in re.findall(r'[a-z]{3,}', prop.address.lower()):
            terms.add(token)

    for agent in Agent.objects.only('name', 'role'):
        for token in re.findall(r'[a-z]{3,}', agent.name.lower()):
            terms.add(token)
        for token in re.findall(r'[a-z]{3,}', agent.role.lower()):
            terms.add(token)

    for hood in Neighborhood.objects.only('name'):
        terms.add(hood.name.lower())
        for token in re.findall(r'[a-z]{3,}', hood.name.lower()):
            terms.add(token)

    for service in FooterService.objects.filter(is_active=True).only('title'):
        terms.add(service.title.lower())
        for token in re.findall(r'[a-z]{3,}', service.title.lower()):
            terms.add(token)

    for testimonial in Testimonial.objects.only('client_name', 'client_role'):
        for token in re.findall(r'[a-z]{3,}', testimonial.client_name.lower()):
            terms.add(token)

    return terms


def _is_greeting(text_lower):
    cleaned = re.sub(r'[!.,?]+', '', text_lower).strip()
    return cleaned in GREETING_WORDS


def _is_project_related(message, has_active_booking=False):
    text_lower = message.strip().lower()
    if not text_lower:
        return False, 'empty'

    if _is_greeting(text_lower):
        return True, 'greeting'

    strong_off_topic = [
        r'\b(weather|forecast|temperature|joke|riddle|poem|poetry|story|song|lyrics|meme|president|prime minister|election|cricket|football|soccer|nba|fifa|movie|actor|recipe|cook|calories|python|javascript|typescript|java|c\+\+|react|django|html|css|sql|leetcode|homework|essay|translate|quantum|physics|chemistry|biology|algebra|calculus|bitcoin|crypto|stock market)\b',
        r'\b(read a book|good book|novel|author|harry potter|book review)\b',
    ]
    for pattern in strong_off_topic:
        if re.search(pattern, text_lower):
            return False, 'off_topic'

    has_explicit_real_estate = bool(
        re.search(
            r'\b(property|properties|house|houses|home|homes|villa|villas|apartment|apartments|loft|penthouse|cabin|commercial|real estate|agent|agents|nelo|tour|booking|book\s+(?:a|this|the|my|property|villa|house|home|apartment|loft|penthouse)|rent|buy|sell|neighborhood|service|services|testimonial|privacy|terms|cookie|inquiry|office)\b',
            text_lower,
        )
    )

    for pattern in OFF_TOPIC_PATTERNS:
        if re.search(pattern, text_lower) and not has_explicit_real_estate:
            return False, 'off_topic'

    if has_active_booking:
        return True, 'booking_context'

    # Accept numeric budget expressions like "$800k", "500000", "under 1m"
    if re.search(r'(?:\$|\bunder\b|\bbelow\b|\bbudget\b|\bmax\b|\bup to\b)?\s*\d+(?:\.\d+)?\s*(?:k|m|million|thousand)\b', text_lower):
        return True, 'budget'
    if re.fullmatch(r'[\$\s\d,\.]+', text_lower):
        return True, 'budget'

    project_terms = _collect_project_terms()
    for term in project_terms:
        if len(term) >= 3 and re.search(rf'\b{re.escape(term)}\b', text_lower):
            return True, 'project'

    return False, 'off_topic'


def _parse_money_value(number_str, unit):
    amount = float(number_str.replace(',', ''))
    unit_lower = (unit or '').lower()
    if unit_lower in {'m', 'million'}:
        return amount * 1_000_000
    if unit_lower in {'k', 'thousand'}:
        return amount * 1_000
    if amount < 100:
        # e.g. "under 2" likely means $2M in luxury real estate only if explicit, leave raw otherwise
        return amount
    return amount


def _extract_property_filters(text):
    text_lower = text.lower()
    filters = {}

    # Detect status
    if re.search(r'\b(for rent|rent|rental|rentals|lease)\b', text_lower):
        filters['status'] = 'FOR_RENT'
    elif re.search(r'\b(for sale|buy|buying|purchase)\b', text_lower):
        filters['status'] = 'FOR_SALE'
    elif re.search(r'\bsold\b', text_lower):
        filters['status'] = 'SOLD'

    # Detect property type
    if re.search(r'\b(villa|villas)\b', text_lower):
        filters['property_type'] = 'VILLA'
    elif re.search(r'\b(apartment|apartments|loft|lofts|penthouse|penthouses|flat|flats)\b', text_lower):
        filters['property_type'] = 'APARTMENT'
    elif re.search(r'\b(house|houses|home|homes|cabin|retreat)\b', text_lower):
        filters['property_type'] = 'HOUSE'
    elif re.search(r'\b(commercial|office|retail)\b', text_lower):
        filters['property_type'] = 'COMMERCIAL'

    # Detect featured
    if re.search(r'\bfeatured\b', text_lower):
        filters['is_featured'] = True

    # Detect city from live database
    cities = list(Property.objects.values_list('city', flat=True).distinct())
    for city in cities:
        if city and re.search(rf'\b{re.escape(city.lower())}\b', text_lower):
            filters['city'] = city
            break

    # Map neighborhood names to properties if no explicit city matched
    if 'city' not in filters:
        neighborhood_city_map = {
            'downtown': ['New York', 'Chicago'],
            'beachfront': ['Miami'],
            'suburban': ['Austin'],
            'mountain view': ['Denver'],
            'mountain': ['Denver'],
        }
        for hood_name, mapped_cities in neighborhood_city_map.items():
            if hood_name in text_lower:
                filters['cities'] = mapped_cities
                break

    # Detect bedrooms / bathrooms
    bed_match = re.search(r'(\d+)\s*\+?\s*(?:bed|beds|bedroom|bedrooms|bhk)\b', text_lower)
    if bed_match:
        filters['min_bedrooms'] = int(bed_match.group(1))

    bath_match = re.search(r'(\d+)\s*\+?\s*(?:bath|baths|bathroom|bathrooms)\b', text_lower)
    if bath_match:
        filters['min_bathrooms'] = int(bath_match.group(1))

    # Detect price ranges
    between_match = re.search(
        r'between\s*\$?([\d,\.]+)\s*(m|million|k|thousand)?\s*(?:and|to|-)\s*\$?([\d,\.]+)\s*(m|million|k|thousand)?',
        text_lower,
    )
    if between_match:
        low = _parse_money_value(between_match.group(1), between_match.group(2))
        high = _parse_money_value(between_match.group(3), between_match.group(4))
        filters['min_price'] = min(low, high)
        filters['max_price'] = max(low, high)
    else:
        max_match = re.search(
            r'(?:under|below|max|maximum|up to|less than|within|budget(?:\s+of)?)\s*\$?([\d,\.]+)\s*(m|million|k|thousand)?',
            text_lower,
        )
        if max_match:
            filters['max_price'] = _parse_money_value(max_match.group(1), max_match.group(2))
        else:
            min_match = re.search(
                r'(?:above|over|min|minimum|at least|more than)\s*\$?([\d,\.]+)\s*(m|million|k|thousand)?',
                text_lower,
            )
            if min_match:
                filters['min_price'] = _parse_money_value(min_match.group(1), min_match.group(2))
            else:
                # Bare price like "$800k" or "3500000"
                bare_match = re.search(r'(?:\$([\d,\.]+)\s*(m|million|k|thousand)?|\b(\d[\d,]{3,})\b|\b(\d+(?:\.\d+)?)\s*(m|million|k|thousand)\b)', text_lower)
                if bare_match:
                    if bare_match.group(1):
                        filters['max_price'] = _parse_money_value(bare_match.group(1), bare_match.group(2))
                    elif bare_match.group(3):
                        filters['max_price'] = _parse_money_value(bare_match.group(3), None)
                    elif bare_match.group(4):
                        filters['max_price'] = _parse_money_value(bare_match.group(4), bare_match.group(5))

    # Detect sort order
    if re.search(r'\b(cheapest|lowest|affordable|budget friendly)\b', text_lower):
        filters['order_by'] = 'price'
    elif re.search(r'\b(most expensive|highest|priciest|top price)\b', text_lower):
        filters['order_by'] = '-price'

    return filters


def _search_properties(text):
    filters = _extract_property_filters(text)
    qs = Property.objects.all()

    # Check exact or partial title match first
    matched_by_title = None
    for prop in qs:
        if prop.title.lower() in text.lower():
            matched_by_title = prop
            break
    if matched_by_title:
        return [matched_by_title], filters, True

    if 'status' in filters:
        qs = qs.filter(status=filters['status'])
    if 'property_type' in filters:
        qs = qs.filter(property_type=filters['property_type'])
    if 'is_featured' in filters:
        qs = qs.filter(is_featured=filters['is_featured'])
    if 'city' in filters:
        qs = qs.filter(city__iexact=filters['city'])
    if 'cities' in filters:
        qs = qs.filter(city__in=filters['cities'])
    if 'min_bedrooms' in filters:
        qs = qs.filter(bedrooms__gte=filters['min_bedrooms'])
    if 'min_bathrooms' in filters:
        qs = qs.filter(bathrooms__gte=filters['min_bathrooms'])
    if 'min_price' in filters:
        qs = qs.filter(price__gte=filters['min_price'])
    if 'max_price' in filters:
        qs = qs.filter(price__lte=filters['max_price'])

    # If no structured filter matched and user didn't ask for "all properties", try keyword search
    if not filters and not re.search(r'\b(all|every|show|list|available|properties|listings)\b', text.lower()):
        keywords = [
            tok for tok in re.findall(r'[a-z0-9]{3,}', text.lower())
            if tok not in {'find', 'search', 'show', 'tell', 'about', 'property', 'properties', 'want', 'need', 'looking', 'for', 'the', 'with', 'book', 'tour'}
        ]
        if keywords:
            q_obj = Q()
            for kw in keywords:
                q_obj |= (
                    Q(title__icontains=kw)
                    | Q(city__icontains=kw)
                    | Q(address__icontains=kw)
                    | Q(description__icontains=kw)
                    | Q(property_type__icontains=kw)
                )
            qs = qs.filter(q_obj)

    if 'order_by' in filters:
        qs = qs.order_by(filters['order_by'])

    results = list(qs[:6])
    return results, filters, False


def _format_property_summary(prop):
    return (
        f"• **{prop.title}** ({prop.city}) — ${prop.price:,.0f} · {prop.get_status_display()} · "
        f"{prop.get_property_type_display()} · {prop.bedrooms} bd / {prop.bathrooms} ba · {prop.area_sqft:,} sqft"
    )


def _maybe_polish_with_gemini(user_message, factual_context, fallback_reply):
    """Optionally polish project-grounded output using Gemini API if GEMINI_API_KEY is configured."""
    api_key = os.getenv('GEMINI_API_KEY', '').strip()
    if not api_key:
        return fallback_reply

    model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}'
    system_instruction = (
        'You are Nelo AI Property Assistant for Nelo Real Estates. '
        'Answer ONLY using the verified project database facts provided below. '
        'Never invent properties, prices, agents, or external facts, and refuse non-project questions.'
    )
    payload = {
        'systemInstruction': {'parts': [{'text': system_instruction}]},
        'contents': [
            {
                'role': 'user',
                'parts': [
                    {
                        'text': (
                            f'User question: {user_message}\n\n'
                            f'Verified Nelo Real Estates database context:\n{factual_context}\n\n'
                            'Provide a concise, helpful response grounded strictly in the verified facts above.'
                        )
                    }
                ],
            }
        ],
        'generationConfig': {'temperature': 0.2, 'maxOutputTokens': 450},
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            text = (
                data.get('candidates', [{}])[0]
                .get('content', {})
                .get('parts', [{}])[0]
                .get('text', '')
                .strip()
            )
            return text or fallback_reply
    except (urllib.error.URLError, Exception):
        logger.debug('Gemini optional polish skipped; using deterministic project answer.')
        return fallback_reply


def handle_assistant_message(message, selected_property_id=None, request=None):
    """Process a user query strictly within the Nelo Real Estates project scope."""
    site_settings = get_site_settings()
    text = (message or '').strip()
    text_lower = text.lower()

    in_scope, reason = _is_project_related(text, has_active_booking=bool(selected_property_id))
    if not in_scope:
        return {
            'in_scope': False,
            'intent': 'OUT_OF_SCOPE',
            'reply': site_settings.assistant_out_of_scope_message,
            'properties': [],
            'agents': [],
            'action': None,
            'suggested_prompts': [
                'Show all properties',
                'Properties in Chicago',
                'Book a property',
                'Meet our agents',
                'Our services',
            ],
        }

    # Greeting
    if reason == 'greeting':
        prop_count = Property.objects.count()
        agent_count = Agent.objects.count()
        return {
            'in_scope': True,
            'intent': 'GREETING',
            'reply': (
                f"Hello! Welcome to {site_settings.company_name}. "
                f"I currently have {prop_count} listed properties and {agent_count} expert agents ready to assist you. "
                "You can ask me to search properties by city/type/budget, book a property or schedule a tour right here, "
                "or ask about our agents, neighborhoods, services, testimonials, and contact details."
            ),
            'properties': [],
            'agents': [],
            'action': None,
            'suggested_prompts': [
                'Show all properties',
                'Properties in Chicago',
                'Luxury villas under $3M',
                'Book a property',
                'Meet our agents',
            ],
        }

    # Legal / Policy queries
    if re.search(r'\b(privacy policy|privacy|terms of service|terms|cookie policy|cookies)\b', text_lower):
        sections = []
        target_modal = 'Privacy Policy'
        if 'privacy' in text_lower:
            sections.append(f"Privacy Policy summary:\n{site_settings.privacy_policy[:420]}...")
            target_modal = 'Privacy Policy'
        elif 'terms' in text_lower:
            sections.append(f"Terms of Service summary:\n{site_settings.terms_of_service[:420]}...")
            target_modal = 'Terms of Service'
        elif 'cookie' in text_lower:
            sections.append(f"Cookie Policy summary:\n{site_settings.cookie_policy[:420]}...")
            target_modal = 'Cookie Policy'
        return {
            'in_scope': True,
            'intent': 'LEGAL_INFO',
            'reply': '\n\n'.join(sections) + '\n\nYou can also click the footer legal links to view the full policy.',
            'properties': [],
            'agents': [],
            'action': {'type': 'OPEN_LEGAL', 'document': target_modal},
            'suggested_prompts': ['Show all properties', 'Contact details', 'Book a property'],
        }

    # Services query
    if re.search(r'\b(service|services|property management|consultation|market analysis|what do you offer)\b', text_lower):
        services = list(FooterService.objects.filter(is_active=True))
        lines = [f"• {s.title}: {s.description}" for s in services]
        reply = (
            f"{site_settings.company_name} offers {len(services)} core real estate services:\n\n"
            + '\n'.join(lines)
            + "\n\nWould you like to inquire about any of these services or browse properties for sale or rent?"
        )
        return {
            'in_scope': True,
            'intent': 'SERVICES_INFO',
            'reply': _maybe_polish_with_gemini(text, '\n'.join(lines), reply),
            'properties': [],
            'agents': [],
            'action': None,
            'suggested_prompts': ['Properties for sale', 'Properties for rent', 'Book a consultation', 'Contact details'],
        }

    # Agents query
    if re.search(r'\b(agent|agents|broker|realtor|team|who works|consultant|specialist)\b', text_lower) or any(
        a.name.lower() in text_lower for a in Agent.objects.only('name')
    ):
        agents = list(Agent.objects.all())
        matched = [a for a in agents if a.name.lower() in text_lower or any(tok in text_lower for tok in a.name.lower().split())]
        target_agents = matched or agents
        serialized = AgentSerializer(target_agents, many=True, context={'request': request}).data
        lines = [
            f"• {a.name} — {a.role}\n  Phone: {a.phone} | Email: {a.email}\n  {a.bio}"
            for a in target_agents
        ]
        reply = f"Here are our {site_settings.company_name} real estate agents:\n\n" + '\n\n'.join(lines)
        return {
            'in_scope': True,
            'intent': 'AGENTS_INFO',
            'reply': _maybe_polish_with_gemini(text, '\n'.join(lines), reply),
            'properties': [],
            'agents': serialized,
            'action': None,
            'suggested_prompts': ['Show all properties', 'Schedule a tour', 'Contact details'],
        }

    # Contact info / Office hours / Why choose us / Stats
    if re.search(r'\b(contact|office|hours|phone|mobile|email|address|reach|call|whatsapp|why choose|stats|statistics|experience|how many)\b', text_lower) and not re.search(r'\b(book|property in|properties in|villa|house|apartment|penthouse|loft|cabin|commercial)\b', text_lower):
        stats = list(SiteStat.objects.all())
        stats_line = ' | '.join(f"{s.value} {s.label}" for s in stats)
        why_points = ', '.join(site_settings.why_choose_us_points or [])
        reply = (
            f"{site_settings.company_name} Contact & Overview:\n"
            f"• Office: {site_settings.office_address_line_1}, {site_settings.office_address_line_2}\n"
            f"• Phone: {site_settings.contact_phone} ({site_settings.office_hours})\n"
            f"• Email: {site_settings.contact_email} ({site_settings.email_response_text})\n"
            f"• Track Record: {stats_line}\n"
            f"• Why Choose Us: {why_points}\n\n"
            "All registered inquiries receive compulsory updates via both Email and Mobile SMS."
        )
        return {
            'in_scope': True,
            'intent': 'COMPANY_INFO',
            'reply': reply,
            'properties': [],
            'agents': [],
            'action': None,
            'suggested_prompts': ['Show all properties', 'Meet our agents', 'Our services', 'Book a property'],
        }

    # Testimonials / Reviews
    if re.search(r'\b(testimonial|testimonials|review|reviews|rating|ratings|feedback|client say)\b', text_lower):
        testimonials = list(Testimonial.objects.all()[:6])
        lines = [f"• {t.client_name} ({t.client_role}) — {t.rating}/5 stars: \"{t.quote}\"" for t in testimonials]
        reply = f"Here is what clients say about {site_settings.company_name}:\n\n" + '\n\n'.join(lines)
        return {
            'in_scope': True,
            'intent': 'TESTIMONIALS_INFO',
            'reply': reply,
            'properties': [],
            'agents': [],
            'action': None,
            'suggested_prompts': ['Show all properties', 'Meet our agents', 'Book a property'],
        }

    # Neighborhoods info (if specifically asking about neighborhoods without booking/filtering)
    if re.search(r'\b(neighborhood|neighborhoods|communities|areas you cover)\b', text_lower) and not re.search(r'\b(book|price|under|below|bedroom)\b', text_lower):
        hoods = list(Neighborhood.objects.all())
        lines = [f"• {h.name}: {h.description}" for h in hoods]
        reply = f"We feature properties across these sought-after neighborhoods:\n\n" + '\n'.join(lines)
        return {
            'in_scope': True,
            'intent': 'NEIGHBORHOODS_INFO',
            'reply': reply,
            'properties': [],
            'agents': [],
            'action': None,
            'suggested_prompts': ['Properties in Downtown', 'Beachfront properties', 'Mountain properties'],
        }

    # Booking / Tour / Buy / Rent / Sell Intent + Property Search
    wants_booking = bool(re.search(r'\b(book|booking|reserve|reservation)\b', text_lower))
    wants_tour = bool(re.search(r'\b(tour|visit|viewing|schedule)\b', text_lower))
    wants_buy = bool(re.search(r'\b(i want to buy|buy a|buying)\b', text_lower))
    wants_rent = bool(re.search(r'\b(i want to rent|rent a|renting)\b', text_lower))
    wants_sell = bool(re.search(r'\b(sell my|sell a|selling)\b', text_lower))

    desired_inquiry_type = 'BOOK_PROPERTY'
    if wants_tour and not wants_booking:
        desired_inquiry_type = 'SCHEDULE_TOUR'
    elif wants_sell:
        desired_inquiry_type = 'SELL'
    elif wants_rent and not wants_booking:
        desired_inquiry_type = 'RENT'
    elif wants_buy and not wants_booking:
        desired_inquiry_type = 'BUY'

    # If user explicitly wants to sell a property, open booking/inquiry form right in chat
    if wants_sell:
        options = list(InquiryTypeOption.objects.filter(is_active=True).values('code', 'label'))
        return {
            'in_scope': True,
            'intent': 'INQUIRY_FORM',
            'reply': (
                "I can submit your property selling inquiry right here! "
                "Please fill in your registered Name, Email, and Mobile Number below — "
                "we compulsorily send updates to both your Email and Mobile Number."
            ),
            'properties': [],
            'agents': [],
            'action': {
                'type': 'OPEN_BOOKING_FORM',
                'inquiry_type': 'SELL',
                'property': None,
                'inquiry_options': options,
            },
            'suggested_prompts': ['Show all properties', 'Market Analysis service'],
        }

    # If a specific property was already selected via context or named in the message
    matches, filters, exact_title_match = _search_properties(text)
    if not matches and selected_property_id:
        selected = Property.objects.filter(pk=selected_property_id).first()
        if selected:
            matches = [selected]

    serialized_props = PropertyListSerializer(matches, many=True, context={'request': request}).data

    if (wants_booking or wants_tour or wants_buy or wants_rent) and len(matches) == 1:
        prop = matches[0]
        options = list(InquiryTypeOption.objects.filter(is_active=True).values('code', 'label'))
        action_word = 'schedule a tour for' if desired_inquiry_type == 'SCHEDULE_TOUR' else 'book'
        return {
            'in_scope': True,
            'intent': 'BOOK_PROPERTY',
            'reply': (
                f"Great choice! Let's {action_word} **{prop.title}** in {prop.city} (${prop.price:,.0f}).\n"
                "Complete the details below — updates will be sent compulsorily to both your Email and Mobile Number."
            ),
            'properties': serialized_props,
            'agents': [],
            'action': {
                'type': 'OPEN_BOOKING_FORM',
                'inquiry_type': desired_inquiry_type,
                'property': serialized_props[0],
                'inquiry_options': options,
            },
            'suggested_prompts': ['Show all properties', 'Meet our agents'],
        }

    if (wants_booking or wants_tour) and len(matches) != 1:
        all_props = matches if matches else list(Property.objects.all()[:6])
        serialized_all = PropertyListSerializer(all_props, many=True, context={'request': request}).data
        action_label = 'schedule a tour' if desired_inquiry_type == 'SCHEDULE_TOUR' else 'book'
        return {
            'in_scope': True,
            'intent': 'SELECT_TO_BOOK',
            'reply': (
                f"I'd be happy to help you {action_label}! "
                "Select any property card below using the Book Property or Schedule Tour button to complete your request right inside the chat."
            ),
            'properties': serialized_all,
            'agents': [],
            'action': {'type': 'SELECT_PROPERTY', 'inquiry_type': desired_inquiry_type},
            'suggested_prompts': ['Chicago', 'Miami', 'New York', 'Under $1M'],
        }

    if matches:
        summaries = [_format_property_summary(p) for p in matches]
        if exact_title_match and len(matches) == 1:
            p = matches[0]
            reply = (
                f"Here are the full details for **{p.title}**:\n"
                f"• Price: ${p.price:,.0f} ({p.get_status_display()})\n"
                f"• Type: {p.get_property_type_display()}\n"
                f"• Location: {p.address}\n"
                f"• Specs: {p.bedrooms} Bedrooms, {p.bathrooms} Bathrooms, {p.area_sqft:,} sqft\n"
                f"• Description: {p.description}\n\n"
                "Click Book Property or Schedule Tour on the card below to reserve it immediately."
            )
        else:
            reply = (
                f"I found {len(matches)} matching {'property' if len(matches) == 1 else 'properties'} in our portfolio:\n\n"
                + '\n'.join(summaries)
                + "\n\nClick Book Property or Schedule Tour on any card below to submit your request right here."
            )
        return {
            'in_scope': True,
            'intent': 'PROPERTY_SEARCH',
            'reply': _maybe_polish_with_gemini(text, '\n'.join(summaries), reply),
            'properties': serialized_props,
            'agents': [],
            'action': None,
            'suggested_prompts': ['Book a property', 'Under $1M', 'For Rent', 'Meet our agents'],
        }

    # No matching properties for valid search filters
    cities = ', '.join(Property.objects.values_list('city', flat=True).distinct())
    return {
        'in_scope': True,
        'intent': 'NO_PROPERTY_MATCH',
        'reply': (
            f"I couldn't find a property matching \"{text}\" right now. "
            f"We currently have listings in: {cities}. "
            "Try asking for one of those cities, a property type (Apartment, Villa, House, Commercial), or say \"Show all properties\"."
        ),
        'properties': [],
        'agents': [],
        'action': None,
        'suggested_prompts': ['Show all properties', 'Properties in Chicago', 'Properties in Miami', 'Under $800k'],
    }
