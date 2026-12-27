from decimal import Decimal
from django.core.management.base import BaseCommand
from api.models import Agent, Property, PropertyImage, Testimonial


class Command(BaseCommand):
    help = 'Seed database with sample real estate data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        Property.objects.all().delete()
        Agent.objects.all().delete()
        Testimonial.objects.all().delete()

        properties_data = [
            {
                'title': 'Luxury Beachfront Villa',
                'description': 'Stunning oceanfront villa with panoramic views, infinity pool, and private beach access. This architectural masterpiece features floor-to-ceiling windows, modern amenities, and exquisite finishes throughout.',
                'price': Decimal('2850000.00'),
                'status': 'FOR_SALE',
                'property_type': 'VILLA',
                'city': 'Miami',
                'address': '1234 Ocean Drive, Miami Beach, FL',
                'bedrooms': 5,
                'bathrooms': 4,
                'area_sqft': 4500,
                'cover_image_fallback_url': '/static/api/images/properties/luxury-beachfront-villa.jpg',
                'is_featured': True,
            },
            {
                'title': 'Modern Downtown Loft',
                'description': 'Chic loft apartment in the heart of the city with exposed brick, high ceilings, and state-of-the-art kitchen. Walking distance to restaurants, shops, and entertainment.',
                'price': Decimal('785000.00'),
                'status': 'FOR_SALE',
                'property_type': 'APARTMENT',
                'city': 'New York',
                'address': '567 Broadway, Manhattan, NY',
                'bedrooms': 2,
                'bathrooms': 2,
                'area_sqft': 1800,
                'cover_image_fallback_url': '/static/api/images/properties/modern-downtown-loft.svg',
                'is_featured': True,
            },
            {
                'title': 'Spacious Family Home',
                'description': 'Beautiful family home in a quiet neighborhood with large backyard, updated kitchen, and finished basement. Perfect for growing families.',
                'price': Decimal('650000.00'),
                'status': 'FOR_SALE',
                'property_type': 'HOUSE',
                'city': 'Austin',
                'address': '890 Maple Street, Austin, TX',
                'bedrooms': 4,
                'bathrooms': 3,
                'area_sqft': 3200,
                'cover_image_fallback_url': '/static/api/images/properties/spacious-family-home.jpg',
                'is_featured': True,
            },
            {
                'title': 'Prime Commercial Space',
                'description': 'High-traffic retail/office space in premium location. Excellent visibility, ample parking, and flexible floor plan. Perfect for established or growing businesses.',
                'price': Decimal('1200000.00'),
                'status': 'FOR_RENT',
                'property_type': 'COMMERCIAL',
                'city': 'Los Angeles',
                'address': '321 Sunset Boulevard, Los Angeles, CA',
                'bedrooms': 0,
                'bathrooms': 2,
                'area_sqft': 2500,
                'cover_image_fallback_url': '/static/api/images/properties/prime-commercial-space.jpg',
                'is_featured': False,
            },
            {
                'title': 'Cozy Mountain Retreat',
                'description': 'Charming cabin nestled in the mountains with breathtaking views, stone fireplace, and wraparound deck. The perfect escape from city life.',
                'price': Decimal('425000.00'),
                'status': 'FOR_SALE',
                'property_type': 'HOUSE',
                'city': 'Denver',
                'address': '456 Pine Ridge Road, Evergreen, CO',
                'bedrooms': 3,
                'bathrooms': 2,
                'area_sqft': 2100,
                'cover_image_fallback_url': '/static/api/images/properties/cozy-mountain-retreat.jpg',
                'is_featured': False,
            },
            {
                'title': 'Elegant Penthouse Suite',
                'description': 'Luxurious top-floor penthouse with 360-degree city views, private terrace, and high-end finishes. Includes concierge service and exclusive amenities.',
                'price': Decimal('3500000.00'),
                'status': 'FOR_SALE',
                'property_type': 'APARTMENT',
                'city': 'Chicago',
                'address': '789 Michigan Avenue, Chicago, IL',
                'bedrooms': 4,
                'bathrooms': 3,
                'area_sqft': 3800,
                'cover_image_fallback_url': '/static/api/images/properties/elegant-penthouse-suite.jpg',
                'is_featured': True,
            },
        ]

        for prop_data in properties_data:
            prop = Property.objects.create(**prop_data)
            PropertyImage.objects.create(
                property=prop,
                image_fallback_url=prop_data['cover_image_fallback_url'],
                caption=f"{prop.title} — Primary View",
            )

        self.stdout.write(self.style.SUCCESS(f'Created {len(properties_data)} properties'))

        agents_data = [
            {
                'name': 'Sarah Johnson',
                'role': 'Senior Real Estate Agent',
                'phone': '+1 (555) 123-4567',
                'email': 'sarah.johnson@realestate.com',
                'photo_fallback_url': '/static/api/images/agents/sarah-johnson.svg',
                'sort_order': 1,
                'bio': 'With over 15 years of experience in luxury real estate, Sarah has helped hundreds of clients find their dream homes. Specializing in waterfront properties and high-end residential sales.',
            },
            {
                'name': 'Michael Chen',
                'role': 'Commercial Property Specialist',
                'phone': '+1 (555) 234-5678',
                'email': 'michael.chen@realestate.com',
                'photo_fallback_url': '/static/api/images/agents/michael-chen.svg',
                'sort_order': 2,
                'bio': 'Michael brings a decade of expertise in commercial real estate, helping businesses find perfect locations. His analytical approach and market knowledge ensure optimal investment decisions.',
            },
            {
                'name': 'Emily Rodriguez',
                'role': 'Residential Sales Agent',
                'phone': '+1 (555) 345-6789',
                'email': 'emily.rodriguez@realestate.com',
                'photo_fallback_url': '/static/api/images/agents/emily-rodriguez.svg',
                'sort_order': 3,
                'bio': 'Emily is passionate about helping first-time buyers navigate the real estate market. Her patient approach and attention to detail make the home buying process smooth and enjoyable.',
            },
            {
                'name': 'David Thompson',
                'role': 'Luxury Property Consultant',
                'phone': '+1 (555) 456-7890',
                'email': 'david.thompson@realestate.com',
                'photo_fallback_url': '/static/api/images/agents/david-thompson.svg',
                'sort_order': 4,
                'bio': 'Specializing in luxury estates and high-net-worth clients, David provides white-glove service and discretion. His extensive network and market insight deliver exceptional results.',
            },
        ]

        for agent_data in agents_data:
            Agent.objects.create(**agent_data)

        self.stdout.write(self.style.SUCCESS(f'Created {len(agents_data)} agents'))

        testimonials_data = [
            {
                'client_name': 'Robert Wilson',
                'client_role': 'Home Buyer',
                'quote': 'Working with this team was an absolute pleasure. They found us the perfect family home within our budget and timeline. Their professionalism and expertise made the entire process seamless.',
                'rating': 5,
                'photo_fallback_url': '/static/api/images/testimonials/robert-wilson.svg',
                'sort_order': 1,
            },
            {
                'client_name': 'Jennifer Martinez',
                'client_role': 'Property Seller',
                'quote': 'I was amazed at how quickly they sold my property! Their marketing strategy was top-notch, and they negotiated a fantastic price. Highly recommend!',
                'rating': 5,
                'photo_fallback_url': '/static/api/images/testimonials/jennifer-martinez.svg',
                'sort_order': 2,
            },
            {
                'client_name': 'James Anderson',
                'client_role': 'First-Time Buyer',
                'quote': 'As a first-time buyer, I was nervous about the process. The team guided me every step of the way and made it so easy. Could not have asked for better support!',
                'rating': 5,
                'photo_fallback_url': '/static/api/images/testimonials/james-anderson.svg',
                'sort_order': 3,
            },
            {
                'client_name': 'Lisa Thompson',
                'client_role': 'Investment Buyer',
                'quote': 'Their knowledge of the market and investment properties is unmatched. They helped me build a profitable real estate portfolio. True professionals!',
                'rating': 5,
                'photo_fallback_url': '/static/api/images/testimonials/lisa-thompson.svg',
                'sort_order': 4,
            },
            {
                'client_name': 'Mark Davis',
                'client_role': 'Commercial Buyer',
                'quote': 'Outstanding service for our commercial property purchase. They understood our business needs and found the perfect location. The ROI has been excellent!',
                'rating': 4,
                'photo_fallback_url': '/static/api/images/testimonials/mark-davis.svg',
                'sort_order': 5,
            },
            {
                'client_name': 'Amanda White',
                'client_role': 'Luxury Home Buyer',
                'quote': 'The attention to detail and personalized service exceeded our expectations. They found our dream home and handled everything flawlessly. Simply the best!',
                'rating': 5,
                'photo_fallback_url': '/static/api/images/testimonials/amanda-white.svg',
                'sort_order': 6,
            },
        ]

        for testimonial_data in testimonials_data:
            Testimonial.objects.create(**testimonial_data)

        self.stdout.write(self.style.SUCCESS(f'Created {len(testimonials_data)} testimonials'))
        self.stdout.write(self.style.SUCCESS('Database seeding completed successfully!'))
