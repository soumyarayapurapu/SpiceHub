import streamlit as st
import os
import time
from abc import ABC, abstractmethod

# =========================================================
# SPICEHUB - ONLINE FOOD ORDERING SYSTEM
# Python + Streamlit | OOP Implementation
# =========================================================

st.set_page_config(
    page_title="SpiceHub | Food Ordering",
    page_icon="🍽️",
    layout="wide"
)


# =========================================================
# OOP CLASSES
# =========================================================

class User(ABC):
    """Abstract parent class for different system roles."""

    def __init__(self, name):
        self._name = name

    @property
    def name(self):
        return self._name

    @abstractmethod
    def show_dashboard(self):
        pass


class Customer(User):
    """Customer browses menu, manages cart and places orders."""

    def __init__(self, name="Guest", address=""):
        super().__init__(name)
        self._address = address
        self.__cart = {}
        self.__orders = []

    @property
    def address(self):
        return self._address

    def update_details(self, name, address):
        self._name = name.strip()
        self._address = address.strip()

    def add_item(self, item):
        key = item["name"]

        if key in self.__cart:
            saved_item, qty = self.__cart[key]
            self.__cart[key] = (saved_item, qty + 1)
        else:
            self.__cart[key] = (item, 1)

    def get_cart(self):
        return dict(self.__cart)

    def set_cart(self, cart):
        self.__cart = dict(cart)

    def add_order(self, order):
        self.__orders.append(order)

    def get_orders(self):
        return list(self.__orders)

    def cancel_order(self, order):
        if order.get("status") == "Waiting for restaurant acceptance":
            if time.time() - order["placed_at"] <= 300:
                order["status"] = "Cancelled"
                return True
        return False

    def show_dashboard(self):
        st.title("🍽️ Customer Dashboard")
        st.caption("Browse the menu, place orders and track deliveries.")


class RestaurantStaff(User):
    """Restaurant staff manages incoming orders."""

    def __init__(self, name="Restaurant Staff"):
        super().__init__(name)

    def accept_order(self, order):
        if order.get("status") == "Waiting for restaurant acceptance":
            order["status"] = "Accepted by restaurant"
            order["estimated_delivery"] = "30–40 minutes"
            order["preparation_status"] = "Preparing"
            return True
        return False

    def reject_order(self, order):
        if order.get("status") == "Waiting for restaurant acceptance":
            order["status"] = "Rejected"
            order["preparation_status"] = "Rejected by restaurant"
            return True
        return False

    def update_preparation_status(self, order, status):
        allowed = ["Preparing", "Ready"]

        if order.get("status") == "Accepted by restaurant" and status in allowed:
            order["preparation_status"] = status

            if status == "Ready":
                order["status"] = "Ready for pickup"

            return True

        return False

    def show_dashboard(self):
        st.title("👨‍🍳 Restaurant Staff Dashboard")
        st.caption("Accept orders and update food preparation.")


class DeliveryPartner(User):
    """Delivery partner manages delivery progress."""

    def __init__(self, name="Delivery Partner"):
        super().__init__(name)

    def assign_delivery(self, order):
        if order.get("status") == "Ready for pickup":
            order["delivery_status"] = "Assigned"
            order["status"] = "Assigned for delivery"
            return True
        return False

    def update_delivery_status(self, order, status):
        allowed = ["Picked Up", "Out for Delivery", "Delivered"]

        if status not in allowed:
            return False

        if order.get("status") not in [
            "Assigned for delivery",
            "Picked Up",
            "Out for Delivery"
        ]:
            return False

        order["delivery_status"] = status
        order["status"] = status
        return True

    def show_dashboard(self):
        st.title("🛵 Delivery Partner Dashboard")
        st.caption("View assigned deliveries and update delivery progress.")


class MenuItem(dict):
    """Menu item entity."""

    def get_details(self):
        return f'{self.get("name")} - ₹{self.get("price")}'


class OrderItem:
    """One menu item and its quantity in an order."""

    def __init__(self, menu_item, quantity):
        self.menu_item = menu_item
        self.quantity = quantity
        self.price = menu_item["price"]

    def calculate_subtotal(self):
        return self.price * self.quantity


class Payment:
    """Payment record. Currently supports COD."""

    def __init__(self, amount, method="Cash on Delivery"):
        self.amount = amount
        self.method = method
        self.payment_status = "Pending"

    def process_payment(self):
        self.payment_status = "Pay on delivery"
        return self.payment_status

    def get_status(self):
        return self.payment_status


class Delivery:
    """Delivery assignment and tracking information."""

    def __init__(self, delivery_person="Not assigned"):
        self.delivery_person = delivery_person
        self.delivery_status = "Not assigned"
        self.delivery_time = None

    def assign_delivery(self, person):
        self.delivery_person = person
        self.delivery_status = "Assigned"

    def update_status(self, status):
        self.delivery_status = status

        if status == "Delivered":
            self.delivery_time = time.strftime("%Y-%m-%d %H:%M:%S")

    def get_tracking_info(self):
        return self.delivery_status


class Notification:
    """Simple in-app notification."""

    def __init__(self, message, notification_type="Order update"):
        self.message = message
        self.sent_at = time.strftime("%Y-%m-%d %H:%M:%S")
        self.type = notification_type

    def send(self):
        return self.message


class Restaurant:
    """Restaurant manages menu items and order decisions."""

    def __init__(self, name="SpiceHub", address=""):
        self.name = name
        self.address = address
        self.rating = 4.5

    def add_menu_items(self, items):
        return len(items)

    def update_menu(self, items):
        return len(items)

    def accept_order(self, staff, order):
        return staff.accept_order(order)

    def reject_order(self, staff, order):
        return staff.reject_order(order)


class Order(dict):
    """Order entity with order-related operations."""

    def add_item(self, item, quantity):
        self.setdefault("items", {})[item["name"]] = (item, quantity)

    def remove_item(self, item_name):
        self.setdefault("items", {}).pop(item_name, None)

    def calculate_total(self):
        return self.get("total", 0)

    def update_status(self, status):
        self["status"] = status

    def cancel_order(self, customer):
        return customer.cancel_order(self)


def get_role_objects():
    """Create role objects once and preserve them across reruns."""

    if "customer_object" not in st.session_state:
        st.session_state.customer_object = Customer()

    if "restaurant_staff_object" not in st.session_state:
        st.session_state.restaurant_staff_object = RestaurantStaff()

    if "delivery_partner_object" not in st.session_state:
        st.session_state.delivery_partner_object = DeliveryPartner()

    if "restaurant_object" not in st.session_state:
        st.session_state.restaurant_object = Restaurant()

    return (
        st.session_state.customer_object,
        st.session_state.restaurant_staff_object,
        st.session_state.delivery_partner_object
    )


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "cart": {},
    "orders": [],
    "customer_name": "",
    "delivery_address": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# BRANDING
# =========================================================

st.sidebar.markdown("# 🍽️ 𝗦𝗽𝗶𝗰𝗲𝗛𝘂𝗯")
st.sidebar.markdown("### Good Food. Good Mood. ❤️")
st.sidebar.caption("Fresh flavours, delivered with love!")
st.sidebar.divider()


# =========================================================
# LOCAL FOOD IMAGES
# =========================================================

IMAGE_FOLDER = "images_food"

SPECIAL_FILENAMES = {
    "Vanilla Ice Cream": "vanilla_icecream.jpg",
    "Chocolate Ice Cream": "chocolate_icecream.jpg",
    "Strawberry Ice Cream": "strawberry_icecream.jpg"
}


def get_food_image(dish_name):
    """Return the local image path for a dish."""

    if dish_name in SPECIAL_FILENAMES:
        filename = SPECIAL_FILENAMES[dish_name]
    else:
        filename = dish_name.lower().replace(" ", "_") + ".jpg"

    image_path = os.path.join(IMAGE_FOLDER, filename)

    if os.path.isfile(image_path):
        return image_path

    return None


# =========================================================
# MENU DATA
# =========================================================

menu = []


def add_dishes(category, dish_list):
    """Add dishes and connect each dish to its JPG photograph."""

    for name, price, description in dish_list:
        menu.append(MenuItem({
            "name": name,
            "category": category,
            "price": price,
            "description": description,
            "image": get_food_image(name)
        }))


# 15 VEGETARIAN DISHES

add_dishes("Veg", [
    ("Paneer Butter Masala", 220, "Paneer in rich and creamy tomato gravy."),
    ("Veg Biryani", 180, "Aromatic rice with vegetables and spices."),
    ("Masala Dosa", 100, "Crispy dosa with potato filling."),
    ("Chole Bhature", 150, "Spicy chickpeas served with fluffy bhature."),
    ("Veg Fried Rice", 160, "Rice tossed with fresh vegetables."),
    ("Margherita Pizza", 250, "Classic pizza topped with cheese."),
    ("Farmhouse Pizza", 320, "Pizza loaded with fresh vegetables."),
    ("Veg Burger", 130, "Crispy vegetable patty with lettuce."),
    ("White Sauce Pasta", 200, "Creamy pasta with herbs."),
    ("Red Sauce Pasta", 190, "Pasta in tangy tomato sauce."),
    ("Paneer Tikka", 210, "Grilled paneer with Indian spices."),
    ("Hakka Noodles", 160, "Stir-fried noodles with vegetables."),
    ("Veg Manchurian", 170, "Vegetable balls in tangy sauce."),
    ("Cheese Sandwich", 120, "Toasted sandwich with melted cheese."),
    ("French Fries", 90, "Golden and crispy potato fries.")
])


# 15 NON-VEGETARIAN DISHES

add_dishes("Non-Veg", [
    ("Chicken Biryani", 240, "Fragrant rice with delicious chicken."),
    ("Chicken Butter Masala", 280, "Chicken in creamy tomato gravy."),
    ("Chicken Fried Rice", 200, "Rice tossed with chicken and spices."),
    ("Chicken Noodles", 210, "Stir-fried noodles with chicken."),
    ("Chicken 65", 220, "Spicy and crispy chicken bites."),
    ("Tandoori Chicken", 320, "Traditional roasted chicken."),
    ("Chicken Tikka", 260, "Grilled chicken with aromatic spices."),
    ("Chicken Burger", 190, "Juicy chicken patty burger."),
    ("Chicken Pizza", 330, "Pizza topped with chicken."),
    ("Egg Fried Rice", 150, "Rice tossed with scrambled eggs."),
    ("Egg Curry", 170, "Boiled eggs in spicy curry."),
    ("Fish Fry", 250, "Crispy fish with spices."),
    ("Fish Curry", 240, "Fish cooked in flavourful gravy."),
    ("Prawn Masala", 310, "Prawns in spicy masala."),
    ("Chicken Shawarma", 180, "Chicken wrap with creamy sauce.")
])


# 10 BEVERAGES

add_dishes("Beverages", [
    ("Cold Coffee", 110, "Chilled coffee with creamy milk."),
    ("Fresh Lime Soda", 70, "Refreshing lime drink."),
    ("Mango Shake", 120, "Thick and sweet mango shake."),
    ("Chocolate Milkshake", 140, "Rich chocolate milkshake."),
    ("Strawberry Smoothie", 150, "Fresh strawberry blended drink."),
    ("Orange Juice", 90, "Fresh and refreshing orange juice."),
    ("Iced Tea", 80, "Chilled tea with a citrus twist."),
    ("Vanilla Shake", 120, "Smooth vanilla milkshake."),
    ("Watermelon Juice", 90, "Fresh watermelon drink."),
    ("Hot Cappuccino", 130, "Coffee topped with creamy foam.")
])


# 10 DESSERTS

add_dishes("Desserts", [
    ("Chocolate Cake", 150, "Rich and soft chocolate cake."),
    ("Vanilla Ice Cream", 90, "Classic creamy vanilla ice cream."),
    ("Chocolate Ice Cream", 110, "Delicious chocolate ice cream."),
    ("Strawberry Ice Cream", 110, "Sweet strawberry flavoured ice cream."),
    ("Brownie", 130, "Warm chocolate brownie."),
    ("Gulab Jamun", 80, "Soft sweets soaked in sugar syrup."),
    ("Rasmalai", 120, "Soft cottage cheese dessert in milk."),
    ("Cheesecake", 180, "Creamy baked cheesecake."),
    ("Chocolate Donut", 100, "Soft donut with chocolate topping."),
    ("Fruit Custard", 100, "Chilled custard with fresh fruits.")
])
# =========================================================
# CART AND BILL FUNCTIONS
# =========================================================

def add_to_cart(item):
    customer.add_item(item)
    st.session_state.cart = customer.get_cart()


def calculate_bill(cart):
    subtotal = sum(
        item["price"] * quantity
        for item, quantity in cart.values()
    )

    gst = round(subtotal * 0.05, 2)
    platform_fee = 10
    delivery_fee = 40
    total = round(subtotal + gst + platform_fee + delivery_fee, 2)

    return subtotal, gst, platform_fee, delivery_fee, total


def update_order_status(order):
    """Automatically accept an order after five minutes."""

    elapsed = time.time() - order["placed_at"]

    if (
        order["status"] == "Waiting for restaurant acceptance"
        and elapsed >= 300
    ):
        order["status"] = "Accepted by restaurant"
        order["estimated_delivery"] = "30–40 minutes"
        order["preparation_status"] = "Preparing"


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

customer, restaurant_staff, delivery_partner = get_role_objects()

role = st.sidebar.selectbox(
    "Choose User Role",
    ["Customer", "Restaurant Staff", "Delivery Partner"]
)


# =========================================================
# CUSTOMER SECTION
# =========================================================

if role == "Customer":

    page = st.sidebar.radio(
        "EXPLORE SPICEHUB",
        ["Home", "Explore Menu", "My Cart", "My Orders"]
    )

    cart_count = sum(
        quantity
        for item, quantity in st.session_state.cart.values()
    )

    st.sidebar.divider()
    st.sidebar.metric("🛒 Items in Cart", cart_count)
    st.sidebar.caption("Thank you for choosing SpiceHub!")

    customer.show_dashboard()

    # =====================================================
    # HOME PAGE
    # =====================================================

    if page == "Home":

        st.title("🍽️ Welcome to SpiceHub!")
        st.subheader("A little happiness, served fresh.")

        st.write(
            "Explore delicious food, discover new flavours "
            "and enjoy your favourite meals at home."
        )

        st.image(
            "https://images.unsplash.com/photo-1547592180-85f173990554?w=1400",
            use_container_width=True
        )

        st.divider()

        st.header("✨ Why Choose SpiceHub?")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.subheader("🥗 Fresh Choices")
            st.write("Explore vegetarian and non-vegetarian dishes.")

        with col2:
            st.subheader("🍰 Sweet Treats")
            st.write("Enjoy delicious desserts and refreshing drinks.")

        with col3:
            st.subheader("🛵 Easy Ordering")
            st.write("Simple ordering with Cash on Delivery.")

        st.divider()

        st.header("🌈 Explore Our Categories")

        category_columns = st.columns(4)

        categories = [
            ("🥬 Vegetarian", "Veg", 15),
            ("🍗 Non-Vegetarian", "Non-Veg", 15),
            ("🥤 Beverages", "Beverages", 10),
            ("🍨 Desserts", "Desserts", 10)
        ]

        for index, (label, category, count) in enumerate(categories):
            with category_columns[index]:
                with st.container(border=True):
                    st.subheader(label)
                    st.write(f"{count} delicious choices")

        st.divider()

        st.header("⭐ Popular Picks")

        popular_names = [
            "Paneer Butter Masala",
            "Chicken Biryani",
            "Chocolate Cake"
        ]

        popular_columns = st.columns(3)

        for index, name in enumerate(popular_names):

            item = next(
                food for food in menu
                if food["name"] == name
            )

            with popular_columns[index]:
                with st.container(border=True):

                    if item["image"]:
                        st.image(
                            item["image"],
                            use_container_width=True
                        )
                    else:
                        st.warning(f"Missing image: {name}")

                    st.subheader(item["name"])
                    st.write(f"₹{item['price']}")

                    if st.button(
                        "🛒 Add to Cart",
                        key=f"popular_{name}",
                        use_container_width=True
                    ):
                        add_to_cart(item)
                        st.success("Added to cart!")


    # =====================================================
    # EXPLORE MENU
    # =====================================================

    elif page == "Explore Menu":

        st.title("🍽️ Explore Our Menu")
        st.write("Choose your favourite dishes from SpiceHub.")

        search = st.text_input(
            "🔍 Search for food",
            placeholder="Search pizza, biryani, burger..."
        )

        selected_category = st.selectbox(
            "Choose Food Category",
            ["All", "Veg", "Non-Veg", "Beverages", "Desserts"]
        )

        filtered_menu = menu

        if selected_category != "All":
            filtered_menu = [
                item for item in filtered_menu
                if item["category"] == selected_category
            ]

        if search:
            filtered_menu = [
                item for item in filtered_menu
                if search.lower() in item["name"].lower()
            ]

        st.divider()

        st.subheader(f"Available Dishes ({len(filtered_menu)})")

        if not filtered_menu:
            st.info("No dishes found. Try another search.")

        else:
            columns = st.columns(3)

            for index, item in enumerate(filtered_menu):

                with columns[index % 3]:

                    with st.container(border=True):

                        if item["image"]:
                            st.image(
                                item["image"],
                                use_container_width=True
                            )
                        else:
                            st.warning(
                                f"Photograph missing for {item['name']}"
                            )

                        st.subheader(item["name"])
                        st.caption(item["category"])
                        st.write(item["description"])

                        st.markdown(f"### ₹{item['price']}")

                        if st.button(
                            "🛒 Add to Cart",
                            key=f"menu_{item['name']}",
                            use_container_width=True
                        ):
                            add_to_cart(item)
                            st.success("Added successfully!")


    # =====================================================
    # MY CART
    # =====================================================

    elif page == "My Cart":

        st.title("🛒 My Shopping Cart")

        if not st.session_state.cart:

            st.info(
                "Your cart is empty. Explore our menu to add dishes!"
            )

        else:

            st.subheader("Your Selected Items")

            for name in list(st.session_state.cart.keys()):

                item, quantity = st.session_state.cart[name]

                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])

                with col1:
                    st.write(f"**{name}**")
                    st.caption(f"₹{item['price']} per item")

                with col2:
                    st.write(f"Quantity: {quantity}")

                with col3:

                    if st.button("+", key=f"plus_{name}"):

                        st.session_state.cart[name] = (
                            item,
                            quantity + 1
                        )

                        customer.set_cart(st.session_state.cart)
                        st.rerun()

                    if st.button("-", key=f"minus_{name}"):

                        if quantity > 1:
                            st.session_state.cart[name] = (
                                item,
                                quantity - 1
                            )
                        else:
                            del st.session_state.cart[name]

                        customer.set_cart(st.session_state.cart)
                        st.rerun()

                with col4:

                    if st.button("Remove", key=f"remove_{name}"):

                        del st.session_state.cart[name]
                        customer.set_cart(st.session_state.cart)
                        st.rerun()

                st.write(
                    f"Item total: ₹{item['price'] * quantity}"
                )

                st.divider()

            if st.session_state.cart:

                subtotal, gst, platform_fee, delivery_fee, total = (
                    calculate_bill(st.session_state.cart)
                )

                st.header("💰 Bill Summary")

                st.write(f"Food Subtotal: ₹{subtotal:.2f}")
                st.write(f"GST (5%): ₹{gst:.2f}")
                st.write(f"Platform Fee: ₹{platform_fee:.2f}")
                st.write(f"Delivery Charges: ₹{delivery_fee:.2f}")

                st.divider()

                st.title(f"Total Payable: ₹{total:.2f}")

                st.caption("All charges are included in the total.")

                st.divider()

                st.header("📦 Delivery Details")

                customer_name = st.text_input(
                    "Your Name",
                    value=st.session_state.customer_name
                )

                delivery_address = st.text_area(
                    "Delivery Address",
                    value=st.session_state.delivery_address,
                    placeholder="Enter your complete delivery address"
                )

                st.divider()

                st.header("💵 Payment Method")

                st.success(
                    "Cash on Delivery (COD) is available. "
                    "Pay in cash when your order arrives."
                )

                st.info("No card or bank details are required.")

                if st.button(
                    "Confirm Order – Cash on Delivery",
                    type="primary",
                    use_container_width=True
                ):

                    if not customer_name.strip():
                        st.error("Please enter your name.")

                    elif not delivery_address.strip():
                        st.error("Please enter your delivery address.")

                    else:

                        customer.update_details(
                            customer_name,
                            delivery_address
                        )

                        order_id = f"SPH{int(time.time() * 1000)}"

                        order = Order({
                            "id": order_id,
                            "customer": customer_name.strip(),
                            "address": delivery_address.strip(),
                            "items": dict(st.session_state.cart),
                            "subtotal": subtotal,
                            "gst": gst,
                            "platform_fee": platform_fee,
                            "delivery_fee": delivery_fee,
                            "total": total,
                            "payment": "Cash on Delivery",
                            "status": "Waiting for restaurant acceptance",
                            "placed_at": time.time(),
                            "estimated_delivery": None,
                            "preparation_status": "Order placed",
                            "delivery_status": "Not assigned"
                        })

                        order["order_items"] = [
                            OrderItem(item, quantity)
                            for item, quantity
                            in st.session_state.cart.values()
                        ]

                        order["payment_record"] = Payment(total)
                        order["payment_record"].process_payment()

                        order["delivery"] = Delivery()

                        order["notification"] = Notification(
                            "Order placed successfully."
                        )

                        customer.add_order(order)

                        st.session_state.orders.append(order)

                        st.session_state.customer_name = (
                            customer_name.strip()
                        )

                        st.session_state.delivery_address = (
                            delivery_address.strip()
                        )

                        st.session_state.cart = {}
                        customer.set_cart({})

                        st.success(
                            "🎉 Your order has been placed successfully!"
                        )

                        st.balloons()

                        st.subheader("Order Confirmation")

                        st.write(f"**Order ID:** {order_id}")
                        st.write(f"**Customer:** {customer_name}")
                        st.write(f"**Total Payable:** ₹{total:.2f}")
                        st.write("**Payment Method:** Cash on Delivery")

                        st.info(
                            "You can cancel this order within five minutes "
                            "while it is waiting for restaurant acceptance. "
                            "Visit My Orders to track it."
                        )
    # =====================================================
    # MY ORDERS
    # =====================================================

    elif page == "My Orders":

        st.title("📦 My Orders")

        if not st.session_state.orders:

            st.info("You haven't placed any orders yet.")

        else:

            @st.fragment(run_every="1s")
            def display_orders():

                for order in reversed(st.session_state.orders):

                    update_order_status(order)

                    elapsed = time.time() - order["placed_at"]

                    with st.container(border=True):

                        st.subheader(f"Order #{order['id']}")

                        st.write(f"**Customer:** {order['customer']}")
                        st.write(f"**Delivery Address:** {order['address']}")
                        st.write(f"**Payment:** {order['payment']}")

                        st.divider()

                        st.write("**Ordered Items**")

                        for name, (item, quantity) in order["items"].items():

                            st.write(
                                f"{name} × {quantity} "
                                f"= ₹{item['price'] * quantity}"
                            )

                        st.divider()

                        st.write(
                            f"Food Subtotal: ₹{order['subtotal']:.2f}"
                        )

                        st.write(f"GST: ₹{order['gst']:.2f}")

                        st.write(
                            f"Platform Fee: ₹{order['platform_fee']:.2f}"
                        )

                        st.write(
                            f"Delivery Charges: ₹{order['delivery_fee']:.2f}"
                        )

                        st.subheader(
                            f"Total Payable: ₹{order['total']:.2f}"
                        )

                        st.divider()

                        status = order["status"]

                        if status == "Waiting for restaurant acceptance":

                            remaining = max(0, 300 - int(elapsed))

                            st.warning(
                                "⏳ Waiting for restaurant acceptance"
                            )

                            st.write(
                                f"Cancellation time remaining: "
                                f"{remaining // 60} min "
                                f"{remaining % 60} sec"
                            )

                            if remaining > 0:

                                if st.button(
                                    "Cancel Order",
                                    key=f"cancel_{order['id']}",
                                    use_container_width=True
                                ):

                                    if order.cancel_order(customer):
                                        order["notification"] = Notification(
                                            "Your order has been cancelled."
                                        )

                                    st.rerun()

                            else:

                                st.info(
                                    "The five-minute cancellation period "
                                    "has ended."
                                )

                        elif status == "Cancelled":

                            st.error("❌ This order has been cancelled.")

                        elif status == "Rejected":

                            st.error(
                                "❌ The restaurant has rejected this order."
                            )

                        else:

                            st.success(
                                f"Current Order Status: {status}"
                            )

                            st.write(
                                "**Preparation Status:** "
                                f"{order.get('preparation_status', 'Not started')}"
                            )

                            st.write(
                                "**Delivery Status:** "
                                f"{order.get('delivery_status', 'Not assigned')}"
                            )

                            if order.get("estimated_delivery"):
                                st.write(
                                    "**Estimated Delivery:** "
                                    f"{order['estimated_delivery']}"
                                )

                            if status == "Delivered":
                                st.success(
                                    "🎉 Your food has been delivered!"
                                )

                            elif status == "Out for Delivery":
                                st.info(
                                    "🛵 Your order is on its way!"
                                )

                            elif status == "Picked Up":
                                st.info(
                                    "Your delivery partner has picked up "
                                    "your order."
                                )

                            elif status == "Ready for pickup":
                                st.info(
                                    "Your order is ready and waiting "
                                    "for the delivery partner."
                                )

                            else:
                                st.info(
                                    "Your order is being processed. "
                                    "Cancellation is no longer available."
                                )

            display_orders()


# =========================================================
# RESTAURANT STAFF SECTION
# =========================================================

elif role == "Restaurant Staff":

    restaurant_staff.show_dashboard()

    if not st.session_state.orders:

        st.info("No customer orders have been placed yet.")

    else:

        for order in reversed(st.session_state.orders):

            status = order["status"]

            if status in [
                "Waiting for restaurant acceptance",
                "Accepted by restaurant",
                "Ready for pickup"
            ]:

                with st.container(border=True):

                    st.subheader(f"Order #{order['id']}")

                    st.write(f"**Customer:** {order['customer']}")
                    st.write(f"**Address:** {order['address']}")
                    st.write(f"**Total:** ₹{order['total']:.2f}")

                    st.write(f"**Current Status:** {status}")

                    st.write("**Ordered Items:**")

                    for name, (item, quantity) in order["items"].items():
                        st.write(f"{name} × {quantity}")

                    st.divider()

                    if status == "Waiting for restaurant acceptance":

                        col1, col2 = st.columns(2)

                        with col1:

                            if st.button(
                                "Accept Order",
                                key=f"accept_{order['id']}",
                                type="primary"
                            ):

                                if restaurant_staff.accept_order(order):

                                    order["notification"] = Notification(
                                        "Your order has been accepted."
                                    )

                                    st.success("Order accepted!")

                                    st.rerun()

                        with col2:

                            if st.button(
                                "Reject Order",
                                key=f"reject_{order['id']}"
                            ):

                                if restaurant_staff.reject_order(order):

                                    order["notification"] = Notification(
                                        "Your order was rejected by the restaurant."
                                    )

                                    st.warning("Order rejected.")

                                    st.rerun()

                    elif status == "Accepted by restaurant":

                        st.info(
                            "The order has been accepted. "
                            "Update its preparation status."
                        )

                        if st.button(
                            "Mark as Ready for Pickup",
                            key=f"ready_{order['id']}",
                            type="primary"
                        ):

                            if restaurant_staff.update_preparation_status(
                                order,
                                "Ready"
                            ):

                                order["notification"] = Notification(
                                    "Your food is ready for pickup."
                                )

                                st.success("Order marked ready!")

                                st.rerun()

                        st.caption(
                            "The order is currently being prepared."
                        )

                    elif status == "Ready for pickup":

                        st.success(
                            "Food is ready. Waiting for delivery partner."
                        )


# =========================================================
# DELIVERY PARTNER SECTION
# =========================================================

elif role == "Delivery Partner":

    delivery_partner.show_dashboard()

    if not st.session_state.orders:

        st.info("No deliveries are available yet.")

    else:

        available_orders = [
            order for order in reversed(st.session_state.orders)
            if order["status"] in [
                "Ready for pickup",
                "Assigned for delivery",
                "Picked Up",
                "Out for Delivery"
            ]
        ]

        if not available_orders:

            st.info(
                "No orders are currently ready for delivery."
            )

        else:

            for order in available_orders:

                with st.container(border=True):

                    st.subheader(f"Order #{order['id']}")

                    st.write(f"**Customer:** {order['customer']}")
                    st.write(f"**Delivery Address:** {order['address']}")
                    st.write(f"**Order Total:** ₹{order['total']:.2f}")

                    st.write(
                        f"**Current Status:** {order['status']}"
                    )

                    st.divider()

                    if order["status"] == "Ready for pickup":

                        st.info(
                            "This order is ready to be assigned "
                            "for delivery."
                        )

                        if st.button(
                            "Assign Delivery to Me",
                            key=f"assign_{order['id']}",
                            type="primary"
                        ):

                            if delivery_partner.assign_delivery(order):

                                order["delivery"].assign_delivery(
                                    delivery_partner.name
                                )

                                order["notification"] = Notification(
                                    "A delivery partner has been assigned."
                                )

                                st.success("Delivery assigned!")

                                st.rerun()

                    elif order["status"] in [
                        "Assigned for delivery",
                        "Picked Up",
                        "Out for Delivery"
                    ]:

                        st.write(
                            "**Delivery Partner:** "
                            f"{delivery_partner.name}"
                        )

                        if order["status"] == "Assigned for delivery":

                            next_status = "Picked Up"

                        elif order["status"] == "Picked Up":

                            next_status = "Out for Delivery"

                        else:

                            next_status = "Delivered"

                        if st.button(
                            f"Update Status: {next_status}",
                            key=f"delivery_{order['id']}",
                            type="primary"
                        ):

                            if delivery_partner.update_delivery_status(
                                order,
                                next_status
                            ):

                                order["delivery"].update_status(
                                    next_status
                                )

                                order["notification"] = Notification(
                                    f"Delivery status updated: {next_status}"
                                )

                                st.success(
                                    f"Status updated to {next_status}!"
                                )

                                st.rerun()


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "© 2026 SpiceHub | Good Food. Good Mood. ❤️"
)