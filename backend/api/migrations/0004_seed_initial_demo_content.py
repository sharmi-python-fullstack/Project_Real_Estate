from decimal import Decimal

from django.db import migrations


def seed_initial_demo_content(apps, schema_editor):
    Property = apps.get_model('api', 'Property')
    Agent = apps.get_model('api', 'Agent')
    Testimonial = apps.get_model('api', 'Testimonial')
    SiteSettings = apps.get_model('api', 'SiteSettings')
    SiteStat = apps.get_model('api', 'SiteStat')
    Neighborhood = apps.get_model('api', 'Neighborhood')

    properties = [
        {
            'slug': 'luxury-beachfront-villa', 'title': 'Luxury Beachfront Villa',
            'description': 'Stunning oceanfront villa with panoramic views, infinity pool, and private beach access. This architectural masterpiece features floor-to-ceiling windows, modern amenities, and exquisite finishes throughout.',
            'price': Decimal('2850000.00'), 'status': 'FOR_SALE', 'property_type': 'VILLA',
            'city': 'Miami', 'address': '1234 Ocean Drive, Miami Beach, FL',
            'bedrooms': 5, 'bathrooms': 4, 'area_sqft': 4500, 'is_featured': True,
        },
        {
            'slug': 'modern-downtown-loft', 'title': 'Modern Downtown Loft',
            'description': 'Chic loft apartment in the heart of the city with exposed brick, high ceilings, and state-of-the-art kitchen. Walking distance to restaurants, shops, and entertainment.',
            'price': Decimal('785000.00'), 'status': 'FOR_SALE', 'property_type': 'APARTMENT',
            'city': 'New York', 'address': '567 Broadway, Manhattan, NY',
            'bedrooms': 2, 'bathrooms': 2, 'area_sqft': 1800, 'is_featured': True,
        },
        {
            'slug': 'spacious-family-home', 'title': 'Spacious Family Home',
            'description': 'Beautiful family home in a quiet neighborhood with large backyard, updated kitchen, and finished basement. Perfect for growing families.',
            'price': Decimal('650000.00'), 'status': 'FOR_SALE', 'property_type': 'HOUSE',
            'city': 'Austin', 'address': '890 Maple Street, Austin, TX',
            'bedrooms': 4, 'bathrooms': 3, 'area_sqft': 3200, 'is_featured': True,
        },
        {
            'slug': 'prime-commercial-space', 'title': 'Prime Commercial Space',
            'description': 'High-traffic retail/office space in premium location. Excellent visibility, ample parking, and flexible floor plan. Perfect for established or growing businesses.',
            'price': Decimal('1200000.00'), 'status': 'FOR_RENT', 'property_type': 'COMMERCIAL',
            'city': 'Los Angeles', 'address': '321 Sunset Boulevard, Los Angeles, CA',
            'bedrooms': 0, 'bathrooms': 2, 'area_sqft': 2500, 'is_featured': False,
        },
        {
            'slug': 'cozy-mountain-retreat', 'title': 'Cozy Mountain Retreat',
            'description': 'Charming cabin nestled in the mountains with breathtaking views, stone fireplace, and wraparound deck. The perfect escape from city life.',
            'price': Decimal('425000.00'), 'status': 'FOR_SALE', 'property_type': 'HOUSE',
            'city': 'Denver', 'address': '456 Pine Ridge Road, Evergreen, CO',
            'bedrooms': 3, 'bathrooms': 2, 'area_sqft': 2100, 'is_featured': False,
        },
        {
            'slug': 'elegant-penthouse-suite', 'title': 'Elegant Penthouse Suite',
            'description': 'Luxurious top-floor penthouse with 360-degree city views, private terrace, and high-end finishes. Includes concierge service and exclusive amenities.',
            'price': Decimal('3500000.00'), 'status': 'FOR_SALE', 'property_type': 'APARTMENT',
            'city': 'Chicago', 'address': '789 Michigan Avenue, Chicago, IL',
            'bedrooms': 4, 'bathrooms': 3, 'area_sqft': 3800, 'is_featured': True,
        },
    ]
    for property_data in properties:
        slug = property_data['slug']
        Property.objects.get_or_create(slug=slug, defaults=property_data)

    agents = [
        {
            'name': 'Sarah Johnson', 'role': 'Senior Real Estate Agent', 'phone': '+1 (555) 123-4567',
            'email': 'sarah.johnson@realestate.com',
            'bio': 'With over 15 years of experience in luxury real estate, Sarah has helped hundreds of clients find their dream homes. Specializing in waterfront properties and high-end residential sales.',
        },
        {
            'name': 'Michael Chen', 'role': 'Commercial Property Specialist', 'phone': '+1 (555) 234-5678',
            'email': 'michael.chen@realestate.com',
            'bio': 'Michael brings a decade of expertise in commercial real estate, helping businesses find perfect locations. His analytical approach and market knowledge ensure optimal investment decisions.',
        },
        {
            'name': 'Emily Rodriguez', 'role': 'Residential Sales Agent', 'phone': '+1 (555) 345-6789',
            'email': 'emily.rodriguez@realestate.com',
            'bio': 'Emily is passionate about helping first-time buyers navigate the real estate market. Her patient approach and attention to detail make the home buying process smooth and enjoyable.',
        },
        {
            'name': 'David Thompson', 'role': 'Luxury Property Consultant', 'phone': '+1 (555) 456-7890',
            'email': 'david.thompson@realestate.com',
            'bio': 'Specializing in luxury estates and high-net-worth clients, David provides white-glove service and discretion. His extensive network and market insight deliver exceptional results.',
        },
    ]
    for agent in agents:
        Agent.objects.get_or_create(email=agent['email'], defaults=agent)

    testimonials = [
        ('Robert Wilson', 'Home Buyer', 'Working with this team was an absolute pleasure. They found us the perfect family home within our budget and timeline. Their professionalism and expertise made the entire process seamless.', 5),
        ('Jennifer Martinez', 'Property Seller', 'I was amazed at how quickly they sold my property! Their marketing strategy was top-notch, and they negotiated a fantastic price. Highly recommend!', 5),
        ('James Anderson', 'First-Time Buyer', 'As a first-time buyer, I was nervous about the process. The team guided me every step of the way and made it so easy. Could not have asked for better support!', 5),
        ('Lisa Thompson', 'Investment Buyer', 'Their knowledge of the market and investment properties is unmatched. They helped me build a profitable real estate portfolio. True professionals!', 5),
        ('Mark Davis', 'Commercial Buyer', 'Outstanding service for our commercial property purchase. They understood our business needs and found the perfect location. The ROI has been excellent!', 4),
        ('Amanda White', 'Luxury Home Buyer', 'The attention to detail and personalized service exceeded our expectations. They found our dream home and handled everything flawlessly. Simply the best!', 5),
    ]
    for client_name, client_role, quote, rating in testimonials:
        Testimonial.objects.get_or_create(
            client_name=client_name,
            defaults={'client_role': client_role, 'quote': quote, 'rating': rating},
        )

    SiteSettings.objects.get_or_create(
        pk=1,
        defaults={
            'why_choose_us_points': [
                'Expert Market Knowledge', 'Personalized Service', 'Fast Response Times', 'Proven Track Record',
            ],
            'footer_services': [
                'Property Sales', 'Property Rentals', 'Property Management', 'Real Estate Consultation', 'Market Analysis',
            ],
        },
    )

    stats = [
        ('500+', 'Properties Sold', 'BUILDING', 1),
        ('1000+', 'Happy Clients', 'USERS', 2),
        ('15+', 'Years Experience', 'AWARD', 3),
        ('98%', 'Client Satisfaction', 'TRENDING', 4),
    ]
    for value, label, icon, sort_order in stats:
        SiteStat.objects.get_or_create(
            label=label,
            defaults={'value': value, 'icon': icon, 'sort_order': sort_order},
        )

    neighborhoods = [
        ('Downtown', 'Urban living at its finest with restaurants, shops, and nightlife', 'https://images.unsplash.com/photo-1480714378408-67cf0d13bc1b?auto=format&fit=crop&w=800&q=80', 1),
        ('Beachfront', 'Luxurious coastal properties with stunning ocean views', 'https://images.unsplash.com/photo-1559827260-dc66d52bef19?auto=format&fit=crop&w=800&q=80', 2),
        ('Suburban', 'Family-friendly neighborhoods with excellent schools', 'https://images.unsplash.com/photo-1560518883-ce09059eeffa?auto=format&fit=crop&w=800&q=80', 3),
        ('Mountain View', 'Peaceful retreats with breathtaking natural surroundings', 'https://images.unsplash.com/photo-1512917774080-9991f1c4c750?auto=format&fit=crop&w=800&q=80', 4),
    ]
    for name, description, image_fallback_url, sort_order in neighborhoods:
        Neighborhood.objects.get_or_create(
            name=name,
            defaults={
                'description': description,
                'image_fallback_url': image_fallback_url,
                'sort_order': sort_order,
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ('api', '0003_sitesettings_logo_image'),
    ]

    operations = [
        migrations.RunPython(seed_initial_demo_content, migrations.RunPython.noop),
    ]
