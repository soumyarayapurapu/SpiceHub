import streamlit as st
import os
import time

# =========================================================
# SPICEHUB - ONLINE FOOD ORDERING SYSTEM
# Customer-side demonstration website
# Python + Streamlit | No manual CSS, HTML, JavaScript or SQL
# =========================================================

st.set_page_config(
    page_title="SpiceHub | Food Ordering",
    page_icon="🍽️",
    layout="wide"
)

# ---------------- SESSION STATE -------------------------

defaults = {
    "cart": {},
    "orders": [],
    "customer_name": "",
    "delivery_address": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- BRANDING ------------------------------

st.sidebar.markdown("# 🍽️ 𝗦𝗽𝗶𝗰𝗲𝗛𝘂𝗯")
st.sidebar.markdown("### Good Food. Good Mood. ❤️")
st.sidebar.caption("Fresh flavours, delivered with love!")
st.sidebar.divider()

# ---------------- LOCAL FOOD IMAGES ---------------------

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


# ---------------- MENU DATA -----------------------------

menu = []


def add_dishes(category, dish_list):
    """Add dishes and connect each dish to its JPG photograph."""

    for name, price, description in dish_list:
        menu.append({
            "name": name,
            "category": category,
            "price": price,
            "description": description,
            "image": get_food_image(name)
        })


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


# ---------------- CART FUNCTIONS ------------------------

def add_to_cart(item):
    name = item["name"]

    if name in st.session_state.cart:
        old_item, quantity = st.session_state.cart[name]
        st.session_state.cart[name] = (old_item, quantity + 1)
    else:
        st.session_state.cart[name] = (item, 1)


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
    """Simulate restaurant acceptance after the cancellation window."""

    elapsed = time.time() - order["placed_at"]

    if (
        order["status"] == "Waiting for restaurant acceptance"
        and elapsed >= 300
    ):
        order["status"] = "Accepted by restaurant"
        order["estimated_delivery"] = "30–40 minutes"


# ---------------- SIDEBAR NAVIGATION --------------------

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


# =========================================================
# HOME PAGE
# =========================================================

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

        item = next(food for food in menu if food["name"] == name)

        with popular_columns[index]:
            with st.container(border=True):

                if item["image"]:
                    st.image(item["image"], use_container_width=True)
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


# =========================================================
# EXPLORE MENU
# =========================================================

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


# =========================================================
# MY CART
# =========================================================

elif page == "My Cart":

    st.title("🛒 My Shopping Cart")

    if not st.session_state.cart:

        st.info("Your cart is empty. Explore our menu to add dishes!")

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
                    st.session_state.cart[name] = (item, quantity + 1)
                    st.rerun()

                if st.button("-", key=f"minus_{name}"):

                    if quantity > 1:
                        st.session_state.cart[name] = (item, quantity - 1)
                    else:
                        del st.session_state.cart[name]

                    st.rerun()

            with col4:

                if st.button("Remove", key=f"remove_{name}"):
                    del st.session_state.cart[name]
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

                    order_id = f"SPH{int(time.time() * 1000)}"

                    order = {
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
                        "estimated_delivery": None
                    }

                    st.session_state.orders.append(order)

                    st.session_state.customer_name = customer_name.strip()
                    st.session_state.delivery_address = delivery_address.strip()

                    st.session_state.cart = {}

                    st.success("🎉 Your order has been placed successfully!")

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


# =========================================================
# MY ORDERS
# =========================================================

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

                    st.write(f"Food Subtotal: ₹{order['subtotal']:.2f}")
                    st.write(f"GST: ₹{order['gst']:.2f}")
                    st.write(f"Platform Fee: ₹{order['platform_fee']:.2f}")
                    st.write(f"Delivery Charges: ₹{order['delivery_fee']:.2f}")

                    st.subheader(
                        f"Total Payable: ₹{order['total']:.2f}"
                    )

                    st.divider()

                    if order["status"] == "Waiting for restaurant acceptance":

                        remaining = max(0, 300 - int(elapsed))

                        st.warning(
                            "⏳ Waiting for restaurant acceptance"
                        )

                        st.write(
                            f"Cancellation time remaining: "
                            f"{remaining // 60} min {remaining % 60} sec"
                        )

                        if remaining > 0:

                            if st.button(
                                "Cancel Order",
                                key=f"cancel_{order['id']}",
                                use_container_width=True
                            ):
                                order["status"] = "Cancelled"
                                st.rerun()

                        else:

                            # Status is updated on the next fragment refresh.
                            st.info(
                                "The five-minute cancellation period has ended."
                            )

                    elif order["status"] == "Cancelled":

                        st.error("❌ This order has been cancelled.")

                    else:

                        st.success("✅ Restaurant accepted your order!")

                        st.write(
                            f"**Estimated Delivery:** "
                            f"{order['estimated_delivery']}"
                        )

                        st.write("**Order Status:** Accepted by restaurant")

                        st.info(
                            "Your order is now being processed. "
                            "Cancellation is no longer available."
                        )

        display_orders()


# ---------------- FOOTER ----------------

st.divider()
st.caption("🍽️ SpiceHub | Good Food. Good Mood. ❤️")

# ---------------- FOOTER ---------------