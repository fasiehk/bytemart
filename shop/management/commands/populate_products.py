from django.core.management.base import BaseCommand
from shop.models import Product

class Command(BaseCommand):
    help = 'Populate the database with sample products'

    def handle(self, *args, **kwargs):
        # Clear existing products (optional)
        Product.objects.all().delete()
        self.stdout.write(self.style.WARNING('Cleared existing products'))

        # Sample products data with images
        products_data = [
            {
                'name': 'Wireless Bluetooth Headphones',
                'description': 'High-quality wireless headphones with noise cancellation and 30-hour battery life. Perfect for music lovers and professionals.',
                'price': 89.99,
                'stock': 25,
                'image': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=400&fit=crop'
            },
            {
                'name': 'Smart Watch Pro',
                'description': 'Advanced fitness tracker with heart rate monitor, GPS, and waterproof design. Track your health 24/7.',
                'price': 199.99,
                'stock': 15,
                'image': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&h=400&fit=crop'
            },
            {
                'name': 'USB-C Fast Charger',
                'description': '65W fast charging adapter compatible with laptops, tablets, and smartphones. Compact and portable design.',
                'price': 34.99,
                'stock': 50,
                'image': 'https://images.unsplash.com/photo-1591290619762-abb2c13f1c38?w=400&h=400&fit=crop'
            },
            {
                'name': 'Mechanical Gaming Keyboard',
                'description': 'RGB backlit mechanical keyboard with customizable keys. Perfect for gaming and typing enthusiasts.',
                'price': 129.99,
                'stock': 0,
                'image': 'https://images.unsplash.com/photo-1511467687858-23d96c32e4ae?w=400&h=400&fit=crop'
            },
            {
                'name': 'Wireless Mouse',
                'description': 'Ergonomic wireless mouse with adjustable DPI settings. Long battery life and comfortable grip.',
                'price': 24.99,
                'stock': 40,
                'image': 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400&h=400&fit=crop'
            },
            {
                'name': '4K Webcam',
                'description': 'Professional 4K webcam with auto-focus and built-in microphone. Ideal for video conferencing and streaming.',
                'price': 149.99,
                'stock': 12,
                'image': 'https://images.unsplash.com/photo-1587826080692-f439cd0b70da?w=400&h=400&fit=crop'
            },
            {
                'name': 'Portable SSD 1TB',
                'description': 'Ultra-fast 1TB portable solid-state drive. Transfer files at lightning speed with USB 3.2 Gen 2.',
                'price': 119.99,
                'stock': 30,
                'image': 'https://images.unsplash.com/photo-1597872200969-2b65d56bd16b?w=400&h=400&fit=crop'
            },
            {
                'name': 'LED Desk Lamp',
                'description': 'Adjustable LED desk lamp with multiple brightness levels and color temperatures. USB charging port included.',
                'price': 45.99,
                'stock': 20,
                'image': 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=400&h=400&fit=crop'
            },
            {
                'name': 'Laptop Stand',
                'description': 'Aluminum laptop stand with ergonomic design. Improves posture and cooling for your laptop.',
                'price': 39.99,
                'stock': 0,
                'image': 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400&h=400&fit=crop'
            },
            {
                'name': 'Phone Case Premium',
                'description': 'Durable protective case with shock absorption. Available in multiple colors with precise cutouts.',
                'price': 19.99,
                'stock': 100,
                'image': 'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=400&h=400&fit=crop'
            },
            {
                'name': 'Bluetooth Speaker',
                'description': 'Portable waterproof Bluetooth speaker with 360-degree sound. 12-hour battery life and deep bass.',
                'price': 59.99,
                'stock': 35,
                'image': 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400&h=400&fit=crop'
            },
            {
                'name': 'HDMI Cable 4K',
                'description': '6ft HDMI 2.1 cable supporting 4K@120Hz and 8K@60Hz. Gold-plated connectors for superior quality.',
                'price': 14.99,
                'stock': 80,
                'image': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&h=400&fit=crop'
            },
            {
                'name': 'Graphics Tablet',
                'description': 'Digital drawing tablet with 8192 levels of pressure sensitivity. Perfect for artists and designers.',
                'price': 179.99,
                'stock': 8,
                'image': 'https://images.unsplash.com/photo-1612198188060-c7c2a3b66eae?w=400&h=400&fit=crop'
            },
            {
                'name': 'External Monitor 27"',
                'description': '27-inch Full HD monitor with IPS panel. Perfect for productivity and entertainment.',
                'price': 249.99,
                'stock': 10,
                'image': 'https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=400&h=400&fit=crop'
            },
            {
                'name': 'Wireless Earbuds',
                'description': 'True wireless earbuds with active noise cancellation. Compact charging case with 24-hour battery.',
                'price': 79.99,
                'stock': 45,
                'image': 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400&h=400&fit=crop'
            },
        ]

        # Create products
        created_count = 0
        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                name=product_data['name'],
                defaults=product_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created product: {product.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Product already exists: {product.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(f'\nSuccessfully added {created_count} products to the database!')
        )
