import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
import json
from PIL import Image, ImageTk
import shutil
import requests
from io import BytesIO
import base64

class RoboticsEcommerceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RoboTech Marketplace - Advanced Robotics E-Commerce")
        self.root.geometry("1400x900")
        self.root.configure(bg='#0a0a1a')
        
        # Create necessary directories
        self.create_directories()
        
        # Database setup
        self.setup_database()
        
        # Current user (for future login system)
        self.current_user = None
        
        # Product categories
        self.categories = ["Complete Robots", "Robotic Arms", "Sensors", "Controllers", 
                          "Motors & Actuators", "Wheels & Tracks", "Batteries & Power", 
                          "Frames & Chassis", "AI Processors", "Vision Systems", "Custom Builds"]
        
        # Cart
        self.cart = []
        
        # Create UI
        self.create_main_ui()
        
        # Load sample data and images if database is empty
        self.load_sample_data()
        
    def create_directories(self):
        """Create necessary directories for the application"""
        directories = ['product_images', 'sample_images', 'user_uploads']
        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory)
    
    def setup_database(self):
        """Initialize the SQLite database and create tables"""
        self.conn = sqlite3.connect('robotics_store.db')
        self.cursor = self.conn.cursor()
        
        # Drop existing tables to start fresh (for development)
        # Comment this out in production
        self.cursor.execute("DROP TABLE IF EXISTS products")
        self.cursor.execute("DROP TABLE IF EXISTS users")
        self.cursor.execute("DROP TABLE IF EXISTS orders")
        self.cursor.execute("DROP TABLE IF EXISTS reviews")
        
        # Products table with enhanced fields
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                description TEXT,
                image_path TEXT,
                stock INTEGER DEFAULT 0,
                features TEXT,
                specifications TEXT,
                created_date TEXT DEFAULT CURRENT_TIMESTAMP,
                rating REAL DEFAULT 5.0,
                vendor TEXT DEFAULT 'RoboTech',
                tags TEXT
            )
        ''')
        
        # Users table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT,
                is_admin INTEGER DEFAULT 0,
                created_date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Orders table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                product_ids TEXT,
                total_amount REAL,
                order_date TEXT DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'Pending',
                shipping_address TEXT
            )
        ''')
        
        # Reviews table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                user_id INTEGER,
                rating INTEGER,
                comment TEXT,
                created_date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def create_sample_images(self):
        """Create sample robotics-themed images using PIL"""
        sample_images = {}
        colors = ['#2c3e50', '#34495e', '#16a085', '#27ae60', '#2980b9', '#8e44ad', '#f39c12', '#c0392b']
        names = ['industrial_arm', 'ai_robot', 'sensor_module', 'motor_assembly', 
                'controller_board', 'vision_camera', 'battery_pack', 'rover_chassis']
        
        for i, name in enumerate(names):
            img = Image.new('RGB', (300, 300), color=colors[i % len(colors)])
            
            # Add some simple shapes to make images more interesting
            from PIL import ImageDraw
            draw = ImageDraw.Draw(img)
            
            # Draw different shapes based on product type
            if 'arm' in name:
                # Draw robotic arm-like shapes
                draw.rectangle([50, 50, 250, 100], fill='#ffffff', outline='#000000')
                draw.rectangle([100, 100, 200, 200], fill='#cccccc', outline='#000000')
            elif 'robot' in name:
                # Draw robot-like shape
                draw.ellipse([100, 50, 200, 150], fill='#ffffff', outline='#000000')
                draw.rectangle([125, 150, 175, 250], fill='#cccccc', outline='#000000')
            elif 'sensor' in name:
                # Draw sensor-like circles
                draw.ellipse([75, 75, 225, 225], fill='#ffffff', outline='#000000')
                draw.ellipse([100, 100, 200, 200], fill='#666666', outline='#000000')
            elif 'motor' in name:
                # Draw motor-like circles
                draw.ellipse([50, 100, 250, 200], fill='#ffffff', outline='#000000')
                draw.ellipse([100, 125, 200, 175], fill='#666666', outline='#000000')
            elif 'controller' in name:
                # Draw circuit board-like pattern
                draw.rectangle([50, 50, 250, 250], fill='#ffffff', outline='#000000')
                for x in range(60, 240, 30):
                    for y in range(60, 240, 30):
                        draw.rectangle([x, y, x+10, y+10], fill='#333333')
            elif 'camera' in name:
                # Draw camera-like shape
                draw.rectangle([75, 75, 225, 200], fill='#ffffff', outline='#000000')
                draw.ellipse([100, 100, 200, 175], fill='#000000')
            elif 'battery' in name:
                # Draw battery-like shape
                draw.rectangle([75, 50, 225, 200], fill='#ffffff', outline='#000000')
                draw.rectangle([100, 200, 200, 225], fill='#ffffff', outline='#000000')
                draw.rectangle([125, 75, 175, 150], fill='#27ae60', outline='#000000')
            elif 'chassis' in name:
                # Draw chassis-like shape
                draw.rectangle([50, 100, 250, 150], fill='#ffffff', outline='#000000')
                draw.ellipse([75, 150, 125, 200], fill='#cccccc', outline='#000000')
                draw.ellipse([175, 150, 225, 200], fill='#cccccc', outline='#000000')
            
            image_path = f"sample_images/{name}.png"
            img.save(image_path, "PNG")
            sample_images[name] = image_path
            print(f"Created sample image: {image_path}")
        
        return sample_images
    
    def load_sample_data(self):
        """Load sample products with custom images"""
        self.cursor.execute("SELECT COUNT(*) FROM products")
        count = self.cursor.fetchone()[0]
        
        if count == 0:
            print("Loading sample data...")
            # Create sample images first
            sample_images = self.create_sample_images()
            
            sample_products = [
                ("Industrial 6-Axis Robotic Arm", "Robotic Arms", 12499.99, 
                 "High-precision industrial robotic arm with 6 degrees of freedom, perfect for manufacturing and assembly lines. Features advanced motion control and collision detection.",
                 "sample_images/industrial_arm.png", 8, 
                 "6 DOF, 10kg Payload, ±0.02mm Repeatability, IP67 Rated", 
                 "Reach: 1500mm, Weight: 145kg, Power: 480V 3-Phase, Controller: YRC1000",
                 "ABB Robotics", "industrial,manufacturing,automation"),
                
                ("Autonomous AI Research Robot", "Complete Robots", 8999.50, 
                 "Advanced research platform with AI capabilities, SLAM navigation, and modular expansion ports. Ideal for research institutions and tech companies.",
                 "sample_images/ai_robot.png", 5, 
                 "ROS 2 Integration, LIDAR, 4K Cameras, AI Processor, Modular Design", 
                 "Size: 60x40x120cm, Weight: 25kg, Battery: 48V 10Ah, Autonomy: 6 hours",
                 "RoboTech AI", "research,autonomous,ai,education"),
                
                ("Multi-Sensor Fusion Module", "Sensors", 1299.99, 
                 "Advanced sensor fusion module combining LIDAR, IMU, and ultrasonic sensors for precise environmental mapping and obstacle detection.",
                 "sample_images/sensor_module.png", 15, 
                 "360° LIDAR, 9-Axis IMU, Ultrasonic Array, Temperature Compensation", 
                 "Range: 40m, Accuracy: ±1cm, Interface: Ethernet/CAN, Power: 12-24V DC",
                 "SensorTech", "sensing,mapping,autonomous,navigation"),
                
                ("High-Torque Brushless Motor Kit", "Motors & Actuators", 449.99, 
                 "Professional-grade brushless DC motor kit with high torque density and precision encoder. Perfect for robotic joints and propulsion systems.",
                 "sample_images/motor_assembly.png", 25, 
                 "Brushless Design, 500W Power, Integrated Encoder, Liquid Cooling", 
                 "Torque: 5Nm, RPM: 3000, Voltage: 48V, Weight: 1.8kg",
                 "MotorWorks", "motion,actuation,high-torque,precision"),
                
                ("Advanced Robot Controller", "Controllers", 799.99, 
                 "Next-generation robot controller with real-time processing, multiple communication protocols, and expandable I/O capabilities.",
                 "sample_images/controller_board.png", 12, 
                 "Dual-Core ARM Cortex, FPGA, 8x USB, Ethernet, CAN, Wireless", 
                 "Processor: 1.8GHz, RAM: 4GB, Storage: 32GB, OS: Linux RT",
                 "ControlSystems", "processing,control,real-time,embedded"),
                
                ("3D Vision Camera System", "Vision Systems", 2299.99, 
                 "High-resolution 3D vision system with depth sensing and object recognition capabilities for advanced robotic applications.",
                 "sample_images/vision_camera.png", 10, 
                 "Stereo Vision, 4K Resolution, Depth Mapping, Object Recognition", 
                 "Resolution: 3840x2160, FPS: 60, Interface: USB 3.0, Range: 0.1-10m",
                 "VisionTech", "vision,3d,recognition,imaging"),
                
                ("High-Capacity Power System", "Batteries & Power", 899.99, 
                 "Advanced lithium-ion power system with smart battery management and fast charging capabilities for extended robot operation.",
                 "sample_images/battery_pack.png", 20, 
                 "Smart BMS, Fast Charging, Cell Balancing, Thermal Protection", 
                 "Capacity: 5kWh, Voltage: 48V, Weight: 8.5kg, Cycle Life: 2000",
                 "PowerCell", "power,battery,energy,extended-runtime"),
                
                ("All-Terrain Rover Platform", "Frames & Chassis", 3499.99, 
                 "Rugged all-terrain rover chassis with independent suspension and modular mounting system for various robotic applications.",
                 "sample_images/rover_chassis.png", 7, 
                 "4WD, Independent Suspension, Aluminum Frame, Water Resistant", 
                 "Size: 80x60x40cm, Weight: 15kg, Payload: 50kg, Ground Clearance: 15cm",
                 "RoverSystems", "chassis,mobile,all-terrain,modular")
            ]
            
            for product in sample_products:
                self.cursor.execute('''
                    INSERT INTO products (name, category, price, description, image_path, stock, features, specifications, vendor, tags)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', product)
            
            self.conn.commit()
            print("Sample data loaded successfully!")
    
    def create_main_ui(self):
        """Create the main user interface"""
        # Style configuration
        self.style = ttk.Style()
        self.style.configure('Custom.TFrame', background='#0a0a1a')
        self.style.configure('Custom.TLabel', background='#0a0a1a', foreground='white')
        self.style.configure('Title.TLabel', background='#0a0a1a', foreground='#00ffcc', font=('Arial', 24, 'bold'))
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create frames for each section
        self.store_frame = ttk.Frame(self.notebook, style='Custom.TFrame')
        self.cart_frame = ttk.Frame(self.notebook, style='Custom.TFrame')
        self.admin_frame = ttk.Frame(self.notebook, style='Custom.TFrame')
        self.dashboard_frame = ttk.Frame(self.notebook, style='Custom.TFrame')
        
        self.notebook.add(self.store_frame, text="🤖 Robotics Store")
        self.notebook.add(self.cart_frame, text="🛒 Shopping Cart")
        self.notebook.add(self.admin_frame, text="⚙️ Admin Panel")
        self.notebook.add(self.dashboard_frame, text="📊 Dashboard")
        
        # Setup each section
        self.setup_store_ui()
        self.setup_cart_ui()
        self.setup_admin_ui()
        self.setup_dashboard_ui()
    
    def setup_store_ui(self):
        """Setup the store interface with product browsing"""
        # Store header
        header_frame = ttk.Frame(self.store_frame)
        header_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(header_frame, text="🤖 RoboTech Marketplace", 
                 style='Title.TLabel').pack(side='left')
        
        # Cart info
        cart_info_frame = ttk.Frame(header_frame)
        cart_info_frame.pack(side='right')
        
        self.cart_count_label = ttk.Label(cart_info_frame, text="Cart: 0", 
                                         style='Custom.TLabel', font=('Arial', 12))
        self.cart_count_label.pack(side='right', padx=10)
        
        # Search and filter area
        filter_frame = ttk.Frame(self.store_frame)
        filter_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(filter_frame, text="🔍 Search:", style='Custom.TLabel').pack(side='left', padx=5)
        self.search_entry = ttk.Entry(filter_frame, width=30, font=('Arial', 10))
        self.search_entry.pack(side='left', padx=5)
        self.search_entry.bind('<KeyRelease>', self.search_products)
        
        ttk.Label(filter_frame, text="📁 Category:", style='Custom.TLabel').pack(side='left', padx=10)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(filter_frame, textvariable=self.category_var, 
                                          values=["All"] + self.categories, state="readonly",
                                          font=('Arial', 10))
        self.category_combo.set("All")
        self.category_combo.pack(side='left', padx=5)
        self.category_combo.bind('<<ComboboxSelected>>', self.filter_by_category)
        
        ttk.Label(filter_frame, text="💰 Price Range:", style='Custom.TLabel').pack(side='left', padx=10)
        self.price_var = tk.StringVar()
        self.price_combo = ttk.Combobox(filter_frame, textvariable=self.price_var,
                                       values=["All", "Under $100", "$100-$500", "$500-$2000", "Over $2000"],
                                       state="readonly", font=('Arial', 10))
        self.price_combo.set("All")
        self.price_combo.pack(side='left', padx=5)
        self.price_combo.bind('<<ComboboxSelected>>', self.filter_by_price)
        
        ttk.Button(filter_frame, text="🔄 Clear Filters", 
                  command=self.clear_filters).pack(side='left', padx=10)
        
        # Products display area
        products_container = ttk.Frame(self.store_frame)
        products_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create a canvas and scrollbar for products
        self.canvas = tk.Canvas(products_container, bg='#162447', highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(products_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas, style='Custom.TFrame')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel to canvas
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        
        # Load products
        self.load_products()
    
    def on_mousewheel(self, event):
        """Handle mousewheel scrolling"""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def get_product_field(self, product, index, default=""):
        """Safely get product field with fallback"""
        try:
            return product[index] if product[index] is not None else default
        except IndexError:
            return default
    
    def load_products(self, products=None):
        """Load products into the store UI"""
        # Clear existing products
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # If no products provided, get all from database
        if products is None:
            self.cursor.execute("SELECT * FROM products")
            products = self.cursor.fetchall()
        
        if not products:
            # Show message if no products found
            no_products_frame = tk.Frame(self.scrollable_frame, bg='#1e2a47')
            no_products_frame.pack(expand=True, fill='both', pady=50)
            
            tk.Label(no_products_frame, text="🤖 No Robotics Products Found", 
                    bg='#1e2a47', fg='white', font=('Arial', 18, 'bold')).pack(pady=10)
            tk.Label(no_products_frame, text="Add some products in the Admin Panel to get started!",
                    bg='#1e2a47', fg='#bdc3c7', font=('Arial', 12)).pack(pady=5)
            return
        
        # Display products in a grid
        row, col = 0, 0
        for product in products:
            product_frame = tk.Frame(self.scrollable_frame, bg='#1e2a47', bd=1, relief='raised')
            product_frame.grid(row=row, column=col, padx=15, pady=15, sticky='nsew')
            product_frame.grid_propagate(False)
            product_frame.config(width=280, height=380)
            
            # Safely get product fields with fallbacks
            product_id = self.get_product_field(product, 0, "N/A")
            product_name = self.get_product_field(product, 1, "Unknown Product")
            product_category = self.get_product_field(product, 2, "Uncategorized")
            product_price = self.get_product_field(product, 3, 0.0)
            product_description = self.get_product_field(product, 4, "No description available")
            product_image = self.get_product_field(product, 5, "")
            product_stock = self.get_product_field(product, 6, 0)
            product_vendor = self.get_product_field(product, 11, "RoboTech")  # Vendor is at index 11
            
            # Product image with enhanced styling
            img_frame = tk.Frame(product_frame, bg='#1e2a47')
            img_frame.pack(pady=10)
            
            img_label = tk.Label(img_frame, bg='#1e2a47')
            img_label.pack()
            
            # Try to load product image, use placeholder if not available
            try:
                if product_image and os.path.exists(product_image):
                    img = Image.open(product_image)
                else:
                    # Create a placeholder image
                    img = Image.new('RGB', (200, 150), color='#34495e')
                    
                img = img.resize((200, 150), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                img_label.configure(image=photo)
                img_label.image = photo  # Keep a reference
            except Exception as e:
                print(f"Error loading image: {e}")
                # Create placeholder
                img = Image.new('RGB', (200, 150), color='#34495e')
                photo = ImageTk.PhotoImage(img)
                img_label.configure(image=photo)
                img_label.image = photo
            
            # Product details
            details_frame = tk.Frame(product_frame, bg='#1e2a47')
            details_frame.pack(fill='x', padx=10)
            
            # Product name
            name_label = tk.Label(details_frame, text=product_name, 
                                bg='#1e2a47', fg='white', font=('Arial', 12, 'bold'),
                                wraplength=250, justify='center')
            name_label.pack(pady=(5, 0))
            
            # Price
            price_label = tk.Label(details_frame, text=f"${float(product_price):.2f}", 
                                 bg='#1e2a47', fg='#00ffcc', font=('Arial', 14, 'bold'))
            price_label.pack(pady=5)
            
            # Category badge
            category_label = tk.Label(details_frame, text=product_category, 
                                    bg='#3498db', fg='white', font=('Arial', 8, 'bold'),
                                    padx=5, pady=2)
            category_label.pack(pady=2)
            
            # Stock information
            stock_color = '#2ecc71' if product_stock > 5 else '#e74c3c'
            stock_label = tk.Label(details_frame, text=f"Stock: {product_stock}", 
                                 bg='#1e2a47', fg=stock_color, font=('Arial', 9))
            stock_label.pack(pady=2)
            
            # Vendor
            vendor_label = tk.Label(details_frame, text=f"By: {product_vendor}", 
                                  bg='#1e2a47', fg='#bdc3c7', font=('Arial', 8))
            vendor_label.pack(pady=2)
            
            # Button frame
            button_frame = tk.Frame(product_frame, bg='#1e2a47')
            button_frame.pack(fill='x', pady=10)
            
            # Add to cart button
            cart_btn = tk.Button(button_frame, text="🛒 Add to Cart", 
                               bg='#27ae60', fg='white', font=('Arial', 10, 'bold'),
                               command=lambda p=product: self.add_to_cart(p),
                               relief='flat', padx=10, pady=5)
            cart_btn.pack(side='left', padx=5, expand=True)
            
            # View details button
            details_btn = tk.Button(button_frame, text="🔍 Details", 
                                  bg='#3498db', fg='white', font=('Arial', 10, 'bold'),
                                  command=lambda p=product: self.show_product_details(p),
                                  relief='flat', padx=10, pady=5)
            details_btn.pack(side='left', padx=5, expand=True)
            
            # Update grid position
            col += 1
            if col > 3:  # 4 products per row
                col = 0
                row += 1
        
        # Update cart count
        self.update_cart_count()
    
    def search_products(self, event=None):
        """Search products by name"""
        search_term = self.search_entry.get()
        category = self.category_var.get()
        price_range = self.price_var.get()
        
        query = "SELECT * FROM products WHERE name LIKE ?"
        params = [f'%{search_term}%']
        
        if category != "All":
            query += " AND category = ?"
            params.append(category)
        
        if price_range != "All":
            if price_range == "Under $100":
                query += " AND price < 100"
            elif price_range == "$100-$500":
                query += " AND price BETWEEN 100 AND 500"
            elif price_range == "$500-$2000":
                query += " AND price BETWEEN 500 AND 2000"
            elif price_range == "Over $2000":
                query += " AND price > 2000"
        
        self.cursor.execute(query, params)
        products = self.cursor.fetchall()
        self.load_products(products)
    
    def filter_by_category(self, event=None):
        """Filter products by category"""
        self.search_products()
    
    def filter_by_price(self, event=None):
        """Filter products by price range"""
        self.search_products()
    
    def clear_filters(self):
        """Clear all filters and show all products"""
        self.search_entry.delete(0, tk.END)
        self.category_combo.set("All")
        self.price_combo.set("All")
        self.load_products()
    
    def add_to_cart(self, product):
        """Add a product to the shopping cart"""
        # Safely get product fields
        product_id = self.get_product_field(product, 0)
        product_name = self.get_product_field(product, 1, "Unknown Product")
        product_price = float(self.get_product_field(product, 3, 0.0))
        product_image = self.get_product_field(product, 5, "")
        product_stock = int(self.get_product_field(product, 6, 0))
        
        # Check if product is already in cart
        for item in self.cart:
            if item['id'] == product_id:
                if item['quantity'] < product_stock:  # Check stock
                    item['quantity'] += 1
                    self.update_cart_ui()
                    messagebox.showinfo("Cart Updated", f"Added another {product_name} to cart")
                else:
                    messagebox.showwarning("Stock Limit", f"Only {product_stock} units available in stock")
                return
        
        # Add new product to cart
        if product_stock > 0:  # Check if product is in stock
            self.cart.append({
                'id': product_id,
                'name': product_name,
                'price': product_price,
                'quantity': 1,
                'image': product_image,
                'stock': product_stock
            })
            
            self.update_cart_ui()
            messagebox.showinfo("Added to Cart", f"{product_name} added to cart")
        else:
            messagebox.showwarning("Out of Stock", f"{product_name} is currently out of stock")
    
    def update_cart_count(self):
        """Update the cart count display"""
        total_items = sum(item['quantity'] for item in self.cart)
        self.cart_count_label.config(text=f"🛒 Cart: {total_items}")
    
    def show_product_details(self, product):
        """Show detailed view of a product"""
        # Safely get product fields
        product_id = self.get_product_field(product, 0)
        product_name = self.get_product_field(product, 1, "Unknown Product")
        product_category = self.get_product_field(product, 2, "Uncategorized")
        product_price = float(self.get_product_field(product, 3, 0.0))
        product_description = self.get_product_field(product, 4, "No description available")
        product_image = self.get_product_field(product, 5, "")
        product_stock = int(self.get_product_field(product, 6, 0))
        product_features = self.get_product_field(product, 7, "No features listed")
        product_specs = self.get_product_field(product, 8, "No specifications")
        product_vendor = self.get_product_field(product, 11, "RoboTech")
        
        details_window = tk.Toplevel(self.root)
        details_window.title(f"Product Details - {product_name}")
        details_window.geometry("700x600")
        details_window.configure(bg='#0a0a1a')
        
        # Main content frame
        main_frame = tk.Frame(details_window, bg='#0a0a1a')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Product image
        img_frame = tk.Frame(main_frame, bg='#0a0a1a')
        img_frame.pack(pady=10)
        
        try:
            if product_image and os.path.exists(product_image):
                img = Image.open(product_image)
            else:
                img = Image.new('RGB', (300, 250), color='#34495e')
            
            img = img.resize((300, 250), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            img_label = tk.Label(img_frame, image=photo, bg='#0a0a1a')
            img_label.image = photo
            img_label.pack()
        except Exception as e:
            print(f"Error loading image: {e}")
        
        # Product details
        details_frame = tk.Frame(main_frame, bg='#0a0a1a')
        details_frame.pack(fill='both', expand=True)
        
        # Product name and price
        header_frame = tk.Frame(details_frame, bg='#0a0a1a')
        header_frame.pack(fill='x', pady=10)
        
        tk.Label(header_frame, text=product_name, bg='#0a0a1a', fg='white',
                font=('Arial', 18, 'bold')).pack(side='left')
        
        tk.Label(header_frame, text=f"${product_price:.2f}", bg='#0a0a1a', fg='#00ffcc',
                font=('Arial', 20, 'bold')).pack(side='right')
        
        # Category and vendor
        info_frame = tk.Frame(details_frame, bg='#0a0a1a')
        info_frame.pack(fill='x', pady=5)
        
        tk.Label(info_frame, text=f"Category: {product_category}", bg='#0a0a1a', fg='#bdc3c7',
                font=('Arial', 10)).pack(side='left')
        
        tk.Label(info_frame, text=f"Vendor: {product_vendor}", bg='#0a0a1a', fg='#bdc3c7',
                font=('Arial', 10)).pack(side='right')
        
        # Description
        desc_frame = tk.Frame(details_frame, bg='#0a0a1a')
        desc_frame.pack(fill='x', pady=10)
        
        tk.Label(desc_frame, text="Description:", bg='#0a0a1a', fg='#3498db',
                font=('Arial', 12, 'bold')).pack(anchor='w')
        
        desc_text = tk.Text(desc_frame, height=4, width=80, bg='#1a1a2e', fg='white',
                           font=('Arial', 10), wrap='word', relief='flat')
        desc_text.insert('1.0', product_description)
        desc_text.config(state='disabled')
        desc_text.pack(fill='x', pady=5)
        
        # Features
        features_frame = tk.Frame(details_frame, bg='#0a0a1a')
        features_frame.pack(fill='x', pady=10)
        
        tk.Label(features_frame, text="Key Features:", bg='#0a0a1a', fg='#3498db',
                font=('Arial', 12, 'bold')).pack(anchor='w')
        
        features_text = tk.Text(features_frame, height=3, width=80, bg='#1a1a2e', fg='white',
                               font=('Arial', 10), wrap='word', relief='flat')
        features_text.insert('1.0', product_features)
        features_text.config(state='disabled')
        features_text.pack(fill='x', pady=5)
        
        # Specifications
        specs_frame = tk.Frame(details_frame, bg='#0a0a1a')
        specs_frame.pack(fill='x', pady=10)
        
        tk.Label(specs_frame, text="Specifications:", bg='#0a0a1a', fg='#3498db',
                font=('Arial', 12, 'bold')).pack(anchor='w')
        
        specs_text = tk.Text(specs_frame, height=3, width=80, bg='#1a1a2e', fg='white',
                            font=('Arial', 10), wrap='word', relief='flat')
        specs_text.insert('1.0', product_specs)
        specs_text.config(state='disabled')
        specs_text.pack(fill='x', pady=5)
        
        # Stock and action buttons
        action_frame = tk.Frame(details_frame, bg='#0a0a1a')
        action_frame.pack(fill='x', pady=20)
        
        stock_color = '#2ecc71' if product_stock > 0 else '#e74c3c'
        stock_text = f"In Stock: {product_stock}" if product_stock > 0 else "Out of Stock"
        
        tk.Label(action_frame, text=stock_text, bg='#0a0a1a', fg=stock_color,
                font=('Arial', 12, 'bold')).pack(side='left')
        
        if product_stock > 0:
            tk.Button(action_frame, text="🛒 Add to Cart", bg='#27ae60', fg='white',
                     font=('Arial', 12, 'bold'), command=lambda: self.add_to_cart(product),
                     relief='flat', padx=20, pady=10).pack(side='right', padx=10)
    
    def setup_cart_ui(self):
        """Setup the shopping cart interface"""
        # Cart header
        header_frame = tk.Frame(self.cart_frame, bg='#0a0a1a')
        header_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(header_frame, text="🛒 Your Shopping Cart", bg='#0a0a1a', fg='white',
                font=('Arial', 20, 'bold')).pack(side='left')
        
        # Cart items frame
        self.cart_items_frame = tk.Frame(self.cart_frame, bg='#0a0a1a')
        self.cart_items_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Cart summary frame
        self.cart_summary_frame = tk.Frame(self.cart_frame, bg='#0a0a1a')
        self.cart_summary_frame.pack(fill='x', padx=10, pady=10)
        
        # Initialize cart UI
        self.update_cart_ui()
    
    def update_cart_ui(self):
        """Update the cart UI with current cart contents"""
        # Clear existing cart items
        for widget in self.cart_items_frame.winfo_children():
            widget.destroy()
        
        for widget in self.cart_summary_frame.winfo_children():
            widget.destroy()
        
        if not self.cart:
            tk.Label(self.cart_items_frame, text="Your cart is empty", bg='#0a0a1a', fg='white',
                    font=('Arial', 16)).pack(expand=True, pady=50)
            return
        
        # Create scrollable frame for cart items
        cart_canvas = tk.Canvas(self.cart_items_frame, bg='#0a0a1a', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.cart_items_frame, orient="vertical", command=cart_canvas.yview)
        scrollable_cart_frame = tk.Frame(cart_canvas, bg='#0a0a1a')
        
        scrollable_cart_frame.bind(
            "<Configure>",
            lambda e: cart_canvas.configure(scrollregion=cart_canvas.bbox("all"))
        )
        
        cart_canvas.create_window((0, 0), window=scrollable_cart_frame, anchor="nw")
        cart_canvas.configure(yscrollcommand=scrollbar.set)
        
        cart_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Display cart items
        for i, item in enumerate(self.cart):
            item_frame = tk.Frame(scrollable_cart_frame, bg='#1a1a2e', bd=1, relief='raised')
            item_frame.pack(fill='x', pady=5, padx=5)
            
            # Product image
            img_label = tk.Label(item_frame, bg='#1a1a2e')
            img_label.grid(row=0, column=0, rowspan=3, padx=10, pady=10)
            
            try:
                if item['image'] and os.path.exists(item['image']):
                    img = Image.open(item['image'])
                else:
                    img = Image.new('RGB', (80, 80), color='#34495e')
                
                img = img.resize((80, 80), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                img_label.configure(image=photo)
                img_label.image = photo
            except Exception as e:
                print(f"Error loading image: {e}")
            
            # Product details
            tk.Label(item_frame, text=item['name'], bg='#1a1a2e', fg='white',
                    font=('Arial', 12, 'bold')).grid(row=0, column=1, sticky='w', pady=5)
            
            tk.Label(item_frame, text=f"${item['price']:.2f} each", bg='#1a1a2e', fg='#00ffcc',
                    font=('Arial', 11)).grid(row=1, column=1, sticky='w')
            
            # Quantity controls
            qty_frame = tk.Frame(item_frame, bg='#1a1a2e')
            qty_frame.grid(row=2, column=1, sticky='w', pady=5)
            
            tk.Button(qty_frame, text="➖", bg='#e74c3c', fg='white', font=('Arial', 10),
                     command=lambda idx=i: self.update_quantity(idx, -1),
                     relief='flat', width=3).pack(side='left')
            
            qty_label = tk.Label(qty_frame, text=str(item['quantity']), bg='#1a1a2e', fg='white',
                                font=('Arial', 11), width=5)
            qty_label.pack(side='left', padx=5)
            
            tk.Button(qty_frame, text="➕", bg='#27ae60', fg='white', font=('Arial', 10),
                     command=lambda idx=i: self.update_quantity(idx, 1),
                     relief='flat', width=3).pack(side='left')
            
            # Stock info
            stock_info = f"Stock: {item['stock']}"
            tk.Label(item_frame, text=stock_info, bg='#1a1a2e', fg='#bdc3c7',
                    font=('Arial', 9)).grid(row=1, column=2, sticky='e', padx=10)
            
            # Remove button
            tk.Button(item_frame, text="🗑️ Remove", bg='#c0392b', fg='white',
                     command=lambda idx=i: self.remove_from_cart(idx),
                     relief='flat', font=('Arial', 10)).grid(row=0, column=2, rowspan=2, padx=10, pady=5)
            
            # Item total
            item_total = item['price'] * item['quantity']
            tk.Label(item_frame, text=f"${item_total:.2f}", bg='#1a1a2e', fg='white',
                    font=('Arial', 12, 'bold')).grid(row=2, column=2, sticky='e', padx=10, pady=5)
        
        # Cart summary
        total = sum(item['price'] * item['quantity'] for item in self.cart)
        item_count = sum(item['quantity'] for item in self.cart)
        shipping = 0 if total > 500 else 49.99
        final_total = total + shipping
        
        summary_frame = tk.Frame(self.cart_summary_frame, bg='#1a1a2e', relief='raised', bd=1)
        summary_frame.pack(fill='x', pady=10)
        
        tk.Label(summary_frame, text="Order Summary", bg='#1a1a2e', fg='white',
                font=('Arial', 14, 'bold')).pack(pady=10)
        
        # Summary details
        details_frame = tk.Frame(summary_frame, bg='#1a1a2e')
        details_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(details_frame, text=f"Items ({item_count}):", bg='#1a1a2e', fg='white',
                font=('Arial', 11)).grid(row=0, column=0, sticky='w')
        tk.Label(details_frame, text=f"${total:.2f}", bg='#1a1a2e', fg='white',
                font=('Arial', 11)).grid(row=0, column=1, sticky='e')
        
        tk.Label(details_frame, text="Shipping:", bg='#1a1a2e', fg='white',
                font=('Arial', 11)).grid(row=1, column=0, sticky='w', pady=5)
        shipping_text = "FREE" if shipping == 0 else f"${shipping:.2f}"
        tk.Label(details_frame, text=shipping_text, bg='#1a1a2e', fg='white',
                font=('Arial', 11)).grid(row=1, column=1, sticky='e', pady=5)
        
        # Total
        total_frame = tk.Frame(summary_frame, bg='#1a1a2e')
        total_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(total_frame, text="Total:", bg='#1a1a2e', fg='#00ffcc',
                font=('Arial', 16, 'bold')).pack(side='left')
        tk.Label(total_frame, text=f"${final_total:.2f}", bg='#1a1a2e', fg='#00ffcc',
                font=('Arial', 16, 'bold')).pack(side='right')
        
        # Checkout button
        tk.Button(self.cart_summary_frame, text="🚀 Proceed to Checkout", 
                 bg='#27ae60', fg='white', font=('Arial', 14, 'bold'),
                 command=self.checkout, relief='flat', padx=30, pady=15).pack(pady=20)
        
        # Update cart count in store
        self.update_cart_count()
    
    def update_quantity(self, index, change):
        """Update the quantity of an item in the cart"""
        new_quantity = self.cart[index]['quantity'] + change
        
        if new_quantity <= 0:
            self.remove_from_cart(index)
        elif new_quantity > self.cart[index]['stock']:
            messagebox.showwarning("Stock Limit", 
                                 f"Only {self.cart[index]['stock']} units available in stock")
        else:
            self.cart[index]['quantity'] = new_quantity
            self.update_cart_ui()
    
    def remove_from_cart(self, index):
        """Remove an item from the cart"""
        product_name = self.cart[index]['name']
        self.cart.pop(index)
        self.update_cart_ui()
        messagebox.showinfo("Removed", f"{product_name} removed from cart")
    
    def checkout(self):
        """Process the checkout (simulated)"""
        if not self.cart:
            messagebox.showwarning("Empty Cart", "Your cart is empty!")
            return
        
        total = sum(item['price'] * item['quantity'] for item in self.cart)
        shipping = 0 if total > 500 else 49.99
        final_total = total + shipping
        
        # Create checkout dialog
        checkout_window = tk.Toplevel(self.root)
        checkout_window.title("Checkout - RoboTech Marketplace")
        checkout_window.geometry("500x400")
        checkout_window.configure(bg='#0a0a1a')
        
        tk.Label(checkout_window, text="🚀 Checkout Summary", bg='#0a0a1a', fg='white',
                font=('Arial', 18, 'bold')).pack(pady=20)
        
        # Order summary
        summary_frame = tk.Frame(checkout_window, bg='#1a1a2e', relief='raised', bd=1)
        summary_frame.pack(fill='x', padx=20, pady=10)
        
        for i, item in enumerate(self.cart):
            item_frame = tk.Frame(summary_frame, bg='#1a1a2e')
            item_frame.pack(fill='x', padx=10, pady=5)
            
            tk.Label(item_frame, text=f"{item['name']} x{item['quantity']}", 
                    bg='#1a1a2e', fg='white', font=('Arial', 10)).pack(side='left')
            tk.Label(item_frame, text=f"${item['price'] * item['quantity']:.2f}", 
                    bg='#1a1a2e', fg='white', font=('Arial', 10)).pack(side='right')
        
        total_frame = tk.Frame(summary_frame, bg='#1a1a2e')
        total_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(total_frame, text="Total:", bg='#1a1a2e', fg='#00ffcc',
                font=('Arial', 12, 'bold')).pack(side='left')
        tk.Label(total_frame, text=f"${final_total:.2f}", bg='#1a1a2e', fg='#00ffcc',
                font=('Arial', 12, 'bold')).pack(side='right')
        
        # Shipping address form
        form_frame = tk.Frame(checkout_window, bg='#0a0a1a')
        form_frame.pack(fill='x', padx=20, pady=20)
        
        tk.Label(form_frame, text="Shipping Address:", bg='#0a0a1a', fg='white',
                font=('Arial', 12, 'bold')).pack(anchor='w', pady=5)
        
        address_text = tk.Text(form_frame, height=4, width=50, bg='#1a1a2e', fg='white',
                             font=('Arial', 10))
        address_text.pack(fill='x', pady=10)
        address_text.insert('1.0', "Enter your shipping address...")
        
        def process_order():
            # Simulate order processing
            order_id = f"ROBOT{len(self.cart)}_{int(total)}_{hash(str(self.cart)) % 10000:04d}"
            
            # Update stock in database
            for item in self.cart:
                self.cursor.execute("UPDATE products SET stock = stock - ? WHERE id = ?", 
                                  (item['quantity'], item['id']))
            self.conn.commit()
            
            messagebox.showinfo("Order Successful!", 
                              f"Thank you for your purchase!\n\n"
                              f"Order ID: {order_id}\n"
                              f"Total: ${final_total:.2f}\n\n"
                              "Your robotics components will be shipped soon!")
            
            # Clear cart and close
            self.cart = []
            self.update_cart_ui()
            checkout_window.destroy()
        
        tk.Button(checkout_window, text="✅ Confirm Order", bg='#27ae60', fg='white',
                 font=('Arial', 12, 'bold'), command=process_order,
                 relief='flat', padx=20, pady=10).pack(pady=20)
    
    def setup_admin_ui(self):
        """Setup the admin panel for managing products"""
        # Admin header
        header_frame = tk.Frame(self.admin_frame, bg='#0a0a1a')
        header_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(header_frame, text="⚙️ Product Management", bg='#0a0a1a', fg='white',
                font=('Arial', 20, 'bold')).pack(side='left')
        
        button_frame = tk.Frame(header_frame, bg='#0a0a1a')
        button_frame.pack(side='right')
        
        tk.Button(button_frame, text="➕ Add New Product", bg='#27ae60', fg='white',
                 command=self.open_add_product_dialog, relief='flat', padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(button_frame, text="🔄 Refresh", bg='#3498db', fg='white',
                 command=self.refresh_admin_list, relief='flat', padx=15, pady=8).pack(side='left', padx=5)
        
        # Products list with enhanced styling
        tree_frame = tk.Frame(self.admin_frame, bg='#0a0a1a')
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create treeview with scrollbar
        self.admin_tree = ttk.Treeview(tree_frame, 
                                      columns=('ID', 'Name', 'Category', 'Price', 'Stock'), 
                                      show='headings', height=15)
        
        # Configure columns
        self.admin_tree.heading('ID', text='ID')
        self.admin_tree.heading('Name', text='Product Name')
        self.admin_tree.heading('Category', text='Category')
        self.admin_tree.heading('Price', text='Price')
        self.admin_tree.heading('Stock', text='Stock')
        
        self.admin_tree.column('ID', width=50, anchor='center')
        self.admin_tree.column('Name', width=300)
        self.admin_tree.column('Category', width=150)
        self.admin_tree.column('Price', width=100, anchor='center')
        self.admin_tree.column('Stock', width=80, anchor='center')
        
        # Scrollbar for treeview
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.admin_tree.yview)
        self.admin_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.admin_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # Action buttons frame
        action_frame = tk.Frame(self.admin_frame, bg='#0a0a1a')
        action_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(action_frame, text="✏️ Edit Selected", bg='#3498db', fg='white',
                 command=self.edit_selected_product, relief='flat', padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(action_frame, text="🗑️ Delete Selected", bg='#e74c3c', fg='white',
                 command=self.delete_selected_product, relief='flat', padx=15, pady=8).pack(side='left', padx=5)
        
        tk.Button(action_frame, text="📊 View Statistics", bg='#9b59b6', fg='white',
                 command=self.show_statistics, relief='flat', padx=15, pady=8).pack(side='left', padx=5)
        
        # Load products into admin list
        self.refresh_admin_list()
    
    def refresh_admin_list(self):
        """Refresh the product list in admin panel"""
        # Clear existing items
        for item in self.admin_tree.get_children():
            self.admin_tree.delete(item)
        
        # Load products from database - removed vendor column for now
        self.cursor.execute("SELECT id, name, category, price, stock FROM products ORDER BY id")
        products = self.cursor.fetchall()
        
        for product in products:
            self.admin_tree.insert('', 'end', values=(
                product[0], product[1], product[2], f"${product[3]:.2f}", product[4]
            ))
    
    def open_add_product_dialog(self, product=None):
        """Open dialog to add or edit a product"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Product" if product is None else "Edit Product")
        dialog.geometry("600x700")
        dialog.configure(bg='#0a0a1a')
        
        # Main form frame
        form_frame = tk.Frame(dialog, bg='#0a0a1a')
        form_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Form fields with enhanced styling
        fields = [
            ("Product Name:", "name", "entry"),
            ("Category:", "category", "combo"),
            ("Price ($):", "price", "entry"),
            ("Stock Quantity:", "stock", "entry"),
            ("Description:", "description", "text"),
            ("Features:", "features", "text"),
            ("Specifications:", "specifications", "text"),
        ]
        
        self.form_widgets = {}
        
        for i, (label, field, widget_type) in enumerate(fields):
            tk.Label(form_frame, text=label, bg='#0a0a1a', fg='white',
                    font=('Arial', 10, 'bold')).grid(row=i, column=0, sticky='w', pady=5)
            
            if widget_type == "entry":
                widget = tk.Entry(form_frame, bg='#1a1a2e', fg='white', insertbackground='white',
                                 font=('Arial', 10), relief='flat')
                widget.grid(row=i, column=1, sticky='ew', pady=5, padx=10)
            elif widget_type == "combo":
                widget = ttk.Combobox(form_frame, values=self.categories, state="readonly",
                                     font=('Arial', 10))
                widget.grid(row=i, column=1, sticky='ew', pady=5, padx=10)
            elif widget_type == "text":
                widget = tk.Text(form_frame, height=3, bg='#1a1a2e', fg='white',
                                font=('Arial', 10), wrap='word', relief='flat')
                widget.grid(row=i, column=1, sticky='ew', pady=5, padx=10)
            
            self.form_widgets[field] = widget
        
        # Image selection
        tk.Label(form_frame, text="Product Image:", bg='#0a0a1a', fg='white',
                font=('Arial', 10, 'bold')).grid(row=len(fields), column=0, sticky='w', pady=5)
        
        image_frame = tk.Frame(form_frame, bg='#0a0a1a')
        image_frame.grid(row=len(fields), column=1, sticky='ew', pady=5, padx=10)
        
        self.image_path_var = tk.StringVar()
        image_entry = tk.Entry(image_frame, textvariable=self.image_path_var, 
                              bg='#1a1a2e', fg='white', state='readonly',
                              font=('Arial', 10), relief='flat')
        image_entry.pack(side='left', fill='x', expand=True)
        
        tk.Button(image_frame, text="📁 Browse", bg='#3498db', fg='white',
                 command=self.select_image, relief='flat').pack(side='right', padx=5)
        
        # Image preview
        self.image_preview_label = tk.Label(form_frame, bg='#1a1a2e')
        self.image_preview_label.grid(row=len(fields)+1, column=1, pady=10)
        
        # Pre-fill form if editing
        if product is not None:
            self.form_widgets['name'].insert(0, self.get_product_field(product, 1, ""))
            self.form_widgets['category'].set(self.get_product_field(product, 2, ""))
            self.form_widgets['price'].insert(0, str(self.get_product_field(product, 3, 0.0)))
            self.form_widgets['stock'].insert(0, str(self.get_product_field(product, 6, 0)))
            self.form_widgets['description'].insert('1.0', self.get_product_field(product, 4, ""))
            self.form_widgets['features'].insert('1.0', self.get_product_field(product, 7, ""))
            self.form_widgets['specifications'].insert('1.0', self.get_product_field(product, 8, ""))
            self.image_path_var.set(self.get_product_field(product, 5, ""))
            
            # Load image preview
            self.preview_image(self.get_product_field(product, 5, ""))
        
        # Configure grid weights
        form_frame.columnconfigure(1, weight=1)
        
        # Submit button
        submit_btn = tk.Button(form_frame, text="💾 Save Product", bg='#27ae60', fg='white',
                              font=('Arial', 12, 'bold'), command=lambda: self.submit_product(product),
                              relief='flat', padx=20, pady=10)
        submit_btn.grid(row=len(fields)+2, column=0, columnspan=2, pady=20)
    
    def select_image(self):
        """Select and preview product image"""
        file_path = filedialog.askopenfilename(
            title="Select Product Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")]
        )
        if file_path:
            self.image_path_var.set(file_path)
            self.preview_image(file_path)
    
    def preview_image(self, image_path):
        """Preview the selected image"""
        try:
            if image_path and os.path.exists(image_path):
                img = Image.open(image_path)
            else:
                img = Image.new('RGB', (150, 150), color='#34495e')
            
            img = img.resize((150, 150), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.image_preview_label.configure(image=photo)
            self.image_preview_label.image = photo
        except Exception as e:
            print(f"Error previewing image: {e}")
    
    def submit_product(self, product=None):
        """Submit the product form"""
        # Validate inputs
        required_fields = ['name', 'category', 'price', 'stock']
        for field in required_fields:
            if not self.form_widgets[field].get().strip():
                messagebox.showerror("Error", f"Please fill in the {field.replace('_', ' ')} field")
                return
        
        try:
            price = float(self.form_widgets['price'].get())
            stock = int(self.form_widgets['stock'].get())
        except ValueError:
            messagebox.showerror("Error", "Price and stock must be valid numbers")
            return
        
        # Handle image
        image_path = self.image_path_var.get()
        if image_path and not (image_path.startswith("sample_images/") or image_path.startswith("product_images/")):
            # Create product_images directory if it doesn't exist
            if not os.path.exists("product_images"):
                os.makedirs("product_images")
            
            # Copy image to application directory
            filename = f"product_{len(os.listdir('product_images')) + 1 if os.path.exists('product_images') else 1}_{os.path.basename(image_path)}"
            new_path = os.path.join("product_images", filename)
            shutil.copy2(image_path, new_path)
            image_path = new_path
        
        # Save to database - using default vendor for now
        product_data = (
            self.form_widgets['name'].get().strip(),
            self.form_widgets['category'].get(),
            price,
            self.form_widgets['description'].get('1.0', 'end-1c').strip(),
            image_path,
            stock,
            self.form_widgets['features'].get('1.0', 'end-1c').strip(),
            self.form_widgets['specifications'].get('1.0', 'end-1c').strip(),
            "RoboTech",  # Default vendor
            ""  # Empty tags for now
        )
        
        if product is None:
            # Add new product
            self.cursor.execute('''
                INSERT INTO products (name, category, price, description, image_path, stock, features, specifications, vendor, tags)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', product_data)
        else:
            # Update existing product
            self.cursor.execute('''
                UPDATE products 
                SET name=?, category=?, price=?, description=?, image_path=?, stock=?, features=?, specifications=?, vendor=?, tags=?
                WHERE id=?
            ''', product_data + (self.get_product_field(product, 0),))
        
        self.conn.commit()
        messagebox.showinfo("Success", "Product saved successfully!")
        
        # Refresh views
        self.refresh_admin_list()
        self.load_products()
        
        # Close dialog
        for widget in self.form_widgets.values():
            if hasattr(widget, 'master'):
                widget.master.master.destroy()
                break
    
    def edit_selected_product(self):
        """Edit the selected product in admin panel"""
        selection = self.admin_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a product to edit")
            return
        
        # Get product ID from selection
        item = self.admin_tree.item(selection[0])
        product_id = item['values'][0]
        
        # Get product details from database
        self.cursor.execute("SELECT * FROM products WHERE id=?", (product_id,))
        product = self.cursor.fetchone()
        
        if product:
            self.open_add_product_dialog(product)
    
    def delete_selected_product(self):
        """Delete the selected product from admin panel"""
        selection = self.admin_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a product to delete")
            return
        
        # Get product ID from selection
        item = self.admin_tree.item(selection[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        
        # Confirm deletion
        if messagebox.askyesno("Confirm Delete", 
                              f"Are you sure you want to delete '{product_name}'?\n\nThis action cannot be undone."):
            self.cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
            self.conn.commit()
            self.refresh_admin_list()
            self.load_products()
            messagebox.showinfo("Deleted", f"'{product_name}' has been deleted successfully")
    
    def show_statistics(self):
        """Show product statistics"""
        self.cursor.execute("SELECT COUNT(*) FROM products")
        total_products = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*), category FROM products GROUP BY category")
        category_stats = self.cursor.fetchall()
        
        self.cursor.execute("SELECT SUM(stock) FROM products")
        total_stock = self.cursor.fetchone()[0] or 0
        
        self.cursor.execute("SELECT AVG(price) FROM products")
        avg_price = self.cursor.fetchone()[0] or 0
        
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Product Statistics")
        stats_window.geometry("400x500")
        stats_window.configure(bg='#0a0a1a')
        
        tk.Label(stats_window, text="📊 Product Statistics", bg='#0a0a1a', fg='white',
                font=('Arial', 18, 'bold')).pack(pady=20)
        
        stats_frame = tk.Frame(stats_window, bg='#1a1a2e', relief='raised', bd=1)
        stats_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Overall statistics
        overall_frame = tk.Frame(stats_frame, bg='#1a1a2e')
        overall_frame.pack(fill='x', padx=20, pady=10)
        
        stats_data = [
            ("Total Products:", f"{total_products}"),
            ("Total Stock:", f"{total_stock} units"),
            ("Average Price:", f"${avg_price:.2f}"),
            ("Categories:", f"{len(category_stats)}")
        ]
        
        for i, (label, value) in enumerate(stats_data):
            tk.Label(overall_frame, text=label, bg='#1a1a2e', fg='white',
                    font=('Arial', 11)).grid(row=i, column=0, sticky='w', pady=5)
            tk.Label(overall_frame, text=value, bg='#1a1a2e', fg='#00ffcc',
                    font=('Arial', 11, 'bold')).grid(row=i, column=1, sticky='e', pady=5)
        
        # Category breakdown
        tk.Label(stats_frame, text="Category Breakdown:", bg='#1a1a2e', fg='white',
                font=('Arial', 12, 'bold')).pack(anchor='w', padx=20, pady=(20, 10))
        
        category_frame = tk.Frame(stats_frame, bg='#1a1a2e')
        category_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        for i, (count, category) in enumerate(category_stats):
            tk.Label(category_frame, text=category, bg='#1a1a2e', fg='white',
                    font=('Arial', 10)).grid(row=i, column=0, sticky='w', pady=2)
            tk.Label(category_frame, text=f"{count} products", bg='#1a1a2e', fg='#3498db',
                    font=('Arial', 10, 'bold')).grid(row=i, column=1, sticky='e', pady=2)
    
    def setup_dashboard_ui(self):
        """Setup the dashboard with analytics"""
        dashboard_frame = tk.Frame(self.dashboard_frame, bg='#0a0a1a')
        dashboard_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        tk.Label(dashboard_frame, text="📈 Robotics Store Dashboard", bg='#0a0a1a', fg='white',
                font=('Arial', 24, 'bold')).pack(pady=20)
        
        # Stats cards
        stats_frame = tk.Frame(dashboard_frame, bg='#0a0a1a')
        stats_frame.pack(fill='x', pady=20)
        
        # Get statistics
        self.cursor.execute("SELECT COUNT(*) FROM products")
        total_products = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT SUM(stock) FROM products")
        total_stock = self.cursor.fetchone()[0] or 0
        
        self.cursor.execute("SELECT COUNT(DISTINCT category) FROM products")
        total_categories = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT AVG(price) FROM products")
        avg_price = self.cursor.fetchone()[0] or 0
        
        stats_data = [
            ("🤖 Total Products", total_products, "#3498db"),
            ("📦 Total Stock", f"{total_stock} units", "#27ae60"),
            ("📁 Categories", total_categories, "#e74c3c"),
            ("💰 Avg Price", f"${avg_price:.2f}", "#f39c12")
        ]
        
        for i, (title, value, color) in enumerate(stats_data):
            card = tk.Frame(stats_frame, bg=color, relief='raised', bd=1)
            card.grid(row=0, column=i, padx=10, sticky='nsew')
            
            tk.Label(card, text=title, bg=color, fg='white',
                    font=('Arial', 12, 'bold')).pack(pady=10)
            tk.Label(card, text=value, bg=color, fg='white',
                    font=('Arial', 16, 'bold')).pack(pady=10)
        
        # Configure equal column weights
        for i in range(len(stats_data)):
            stats_frame.columnconfigure(i, weight=1)
        
        # Recent products
        recent_frame = tk.Frame(dashboard_frame, bg='#1a1a2e', relief='raised', bd=1)
        recent_frame.pack(fill='both', expand=True, pady=20)
        
        tk.Label(recent_frame, text="🆕 Recent Products", bg='#1a1a2e', fg='white',
                font=('Arial', 16, 'bold')).pack(pady=15)
        
        # Get recent products
        self.cursor.execute("SELECT name, category, price, stock FROM products ORDER BY id DESC LIMIT 5")
        recent_products = self.cursor.fetchall()
        
        for i, (name, category, price, stock) in enumerate(recent_products):
            product_frame = tk.Frame(recent_frame, bg='#1a1a2e')
            product_frame.pack(fill='x', padx=20, pady=5)
            
            tk.Label(product_frame, text=name, bg='#1a1a2e', fg='white',
                    font=('Arial', 11)).pack(side='left')
            tk.Label(product_frame, text=category, bg='#3498db', fg='white',
                    font=('Arial', 9), padx=5, pady=2).pack(side='left', padx=10)
            tk.Label(product_frame, text=f"${float(price):.2f}", bg='#1a1a2e', fg='#00ffcc',
                    font=('Arial', 11, 'bold')).pack(side='right')
            tk.Label(product_frame, text=f"Stock: {stock}", bg='#1a1a2e', fg='#bdc3c7',
                    font=('Arial', 9)).pack(side='right', padx=10)

def main():
    root = tk.Tk()
    app = RoboticsEcommerceApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()