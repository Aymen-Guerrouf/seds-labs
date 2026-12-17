"""
SEDS Lab 7 — Gradio challenges combined into one deployable application.

The notebook (`SEDS_Lab_GR_SOLVED.ipynb`) is the lab report; this file is the
single entrypoint used for live deployment (Hugging Face Spaces, Render, ...).

Run locally:
    python app.py

Deploy on Hugging Face Spaces:
    create a Gradio Space and copy this folder's contents into it.
"""

from __future__ import annotations

import copy
import os
import time

import gradio as gr
import numpy as np
import pandas as pd
import plotly.express as px
from PIL import Image, ImageFilter, ImageOps

# --------------------------------------------------------------------------- #
# ZeroGPU compatibility
# --------------------------------------------------------------------------- #
# Free Hugging Face accounts can only host Gradio Spaces on ZeroGPU, and ZeroGPU
# refuses to start a Space that contains no function decorated with @spaces.GPU.
# This application is CPU-only, so we declare a no-op placeholder: it satisfies
# the startup check, is never called, and therefore consumes no GPU quota.
# The `spaces` package only exists inside the Hugging Face Spaces runtime, so the
# import is optional for local development.
try:
    import spaces

    @spaces.GPU
    def _zerogpu_startup_placeholder():
        """Satisfy the ZeroGPU startup check; never called."""
        return None

except ImportError:
    pass


# --------------------------------------------------------------------------- #
# Iris data (UCI online, scikit-learn offline fallback)
# --------------------------------------------------------------------------- #

def load_iris_data() -> pd.DataFrame:
    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/iris/iris.data"
    columns = ["sepal_length", "sepal_width", "petal_length", "petal_width", "species"]
    try:
        df = pd.read_csv(url, names=columns)
        if df.empty:
            raise ValueError("empty dataset")
        return df
    except Exception:
        from sklearn.datasets import load_iris

        iris = load_iris(as_frame=True)
        df = iris.frame.rename(
            columns={
                "sepal length (cm)": "sepal_length",
                "sepal width (cm)": "sepal_width",
                "petal length (cm)": "petal_length",
                "petal width (cm)": "petal_width",
            }
        ).drop(columns=["target"])
        df["species"] = iris.target_names[iris.target]
        return df


IRIS = load_iris_data()
NUMERIC_COLUMNS = IRIS.select_dtypes(include="number").columns.tolist()


# --------------------------------------------------------------------------- #
# Challenges 1 & 2 — Iris row lookup
# --------------------------------------------------------------------------- #
def get_iris_row(row_num):
    if row_num is None or pd.isna(row_num):
        return {"error": "Please enter a row number."}
    try:
        row_num = int(row_num)
    except (TypeError, ValueError):
        return {"error": "The row index must be an integer."}
    if not 0 <= row_num < len(IRIS):
        return {"error": f"Row index must be between 0 and {len(IRIS) - 1}."}
    row = IRIS.iloc[row_num]
    return {
        "row_index": row_num,
        "sepal_length": float(row["sepal_length"]),
        "sepal_width": float(row["sepal_width"]),
        "petal_length": float(row["petal_length"]),
        "petal_width": float(row["petal_width"]),
        "species": str(row["species"]),
    }


# --------------------------------------------------------------------------- #
# Challenge 3 — Mean of a selected column
# --------------------------------------------------------------------------- #
def calculate_mean(column_name):
    if column_name not in NUMERIC_COLUMNS:
        return None
    return round(float(IRIS[column_name].mean()), 4)


# --------------------------------------------------------------------------- #
# Challenge 4 — Shopping cart with gr.State
# --------------------------------------------------------------------------- #
PRODUCTS = {
    "Apple": 1.50,
    "Banana": 0.75,
    "Orange": 1.20,
    "Milk": 2.40,
    "Bread": 3.10,
    "Coffee": 7.50,
}
CART_COLUMNS = ["Product", "Unit price (USD)", "Quantity", "Subtotal (USD)"]


def empty_cart():
    return {"items": [], "total": 0.0}


def cart_view(cart):
    rows = [
        {
            "Product": item["product"],
            "Unit price (USD)": item["price"],
            "Quantity": item["quantity"],
            "Subtotal (USD)": round(item["price"] * item["quantity"], 2),
        }
        for item in cart["items"]
    ]
    table = pd.DataFrame(rows, columns=CART_COLUMNS)
    total = float(
        round(sum(item["price"] * item["quantity"] for item in cart["items"]), 2)
    )
    return table, total


def finalize(cart, message):
    cart["total"] = float(
        round(sum(item["price"] * item["quantity"] for item in cart["items"]), 2)
    )
    table, total = cart_view(cart)
    return cart, table, total, message


def add_to_cart(product, quantity, cart):
    cart = copy.deepcopy(cart)
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = 0
    if product not in PRODUCTS:
        return finalize(cart, "⚠️ Unknown product.")
    if quantity <= 0:
        return finalize(cart, "⚠️ Quantity must be a positive integer.")

    for item in cart["items"]:
        if item["product"] == product:
            item["quantity"] += quantity
            break
    else:
        cart["items"].append(
            {"product": product, "price": PRODUCTS[product], "quantity": quantity}
        )
    return finalize(cart, f"✅ Added {quantity} × {product}.")


def update_quantity(product, quantity, cart):
    cart = copy.deepcopy(cart)
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = 0

    item = next((i for i in cart["items"] if i["product"] == product), None)
    if item is None:
        return finalize(cart, f"⚠️ {product} is not in the cart.")
    if quantity <= 0:
        cart["items"] = [i for i in cart["items"] if i["product"] != product]
        return finalize(cart, f"🗑️ Removed {product} (quantity set to 0).")
    item["quantity"] = quantity
    return finalize(cart, f"✅ {product} quantity updated to {quantity}.")


def remove_item(product, cart):
    cart = copy.deepcopy(cart)
    before = len(cart["items"])
    cart["items"] = [i for i in cart["items"] if i["product"] != product]
    if len(cart["items"]) == before:
        return finalize(cart, f"⚠️ {product} is not in the cart.")
    return finalize(cart, f"🗑️ Removed {product} from the cart.")


def clear_cart():
    return finalize(empty_cart(), "🧹 Cart cleared.")


# --------------------------------------------------------------------------- #
# Challenge 5 — Chatbot with message counting
# --------------------------------------------------------------------------- #
def chat_user(user_message, history):
    history = history or []
    if not user_message or not user_message.strip():
        return "", history
    return "", history + [{"role": "user", "content": user_message}]


def chat_bot(history):
    history = history or []
    user_messages = [m["content"] for m in history if m["role"] == "user"]
    total_messages = len(history)
    last_user = user_messages[-1] if user_messages else ""
    time.sleep(0.6)
    reply = (
        f"You said: **{last_user}**\n\n"
        f"📊 History: **{total_messages}** message(s), "
        f"including **{len(user_messages)}** from you. "
        f"With this reply it becomes **{total_messages + 1}**."
    )
    return history + [{"role": "assistant", "content": reply}]


# --------------------------------------------------------------------------- #
# Challenge 6 — Filtered Iris scatter
# --------------------------------------------------------------------------- #
def filter_iris_plot(min_sepal_length):
    filtered = IRIS[IRIS["sepal_length"] >= min_sepal_length]
    if filtered.empty:
        fig = px.scatter(title=f"No flowers with sepal length ≥ {min_sepal_length:.1f} cm")
        fig.update_layout(
            height=460,
            xaxis_title="Sepal length (cm)",
            yaxis_title="Sepal width (cm)",
        )
        return fig

    fig = px.scatter(
        filtered,
        x="sepal_length",
        y="sepal_width",
        color="species",
        symbol="species",
        size="petal_length",
        size_max=18,
        hover_data=["petal_length", "petal_width"],
        title=f"{len(filtered)} flower(s) with sepal length ≥ {min_sepal_length:.1f} cm",
        labels={
            "sepal_length": "Sepal length (cm)",
            "sepal_width": "Sepal width (cm)",
            "petal_length": "Petal length (cm)",
            "petal_width": "Petal width (cm)",
            "species": "Species",
        },
    )
    fig.update_layout(height=520, legend_title_text="Species")
    return fig


# --------------------------------------------------------------------------- #
# Challenge 9 — Image filters
# --------------------------------------------------------------------------- #
def _rgb(image):
    return image.convert("RGB")


def grayscale(image):
    return ImageOps.grayscale(_rgb(image)).convert("RGB")


def sepia(image):
    matrix = (
        0.393, 0.769, 0.189, 0.0,
        0.349, 0.686, 0.168, 0.0,
        0.272, 0.534, 0.131, 0.0,
    )
    return _rgb(image).convert("RGB", matrix)


def blur(image):
    return _rgb(image).filter(ImageFilter.GaussianBlur(radius=2))


def sharpen(image):
    return _rgb(image).filter(ImageFilter.SHARPEN)


def edge_enhance(image):
    return _rgb(image).filter(ImageFilter.EDGE_ENHANCE_MORE)


def emboss(image):
    return _rgb(image).filter(ImageFilter.EMBOSS)


def invert(image):
    return ImageOps.invert(_rgb(image))


FILTER_FUNCTIONS = {
    "Grayscale": grayscale,
    "Sepia": sepia,
    "Blur": blur,
    "Sharpen": sharpen,
    "Edge Enhance": edge_enhance,
    "Emboss": emboss,
    "Invert": invert,
}
FILTER_CHOICES = [
    "Original",
    "Blur",
    "Sharpen",
    "Edge Enhance",
    "Emboss",
    "Grayscale",
    "Sepia",
    "Invert",
]


def apply_filters(image, filter_choices):
    if image is None:
        return None
    result = _rgb(image)
    for name in FILTER_CHOICES:
        if name in filter_choices and name in FILTER_FUNCTIONS:
            result = FILTER_FUNCTIONS[name](result)
    return result


# --------------------------------------------------------------------------- #
# UI
# --------------------------------------------------------------------------- #
CATALOG = pd.DataFrame(
    {"Product": list(PRODUCTS), "Price (USD)": list(PRODUCTS.values())}
)

with gr.Blocks(title="SEDS Lab 7 — Gradio") as demo:
    gr.Markdown("# 🚀 SEDS Lab 7 — Gradio Challenges")
    gr.Markdown(
        "A single deployment containing the six Gradio challenges: Iris lookup, "
        "column statistics, shopping cart state, a memoryful chatbot, a live Plotly "
        "filter and a multi-filter image processor."
    )

    with gr.Tabs():
        # ------------------------- Challenges 1 & 2 -------------------------
        with gr.Tab("1–2 · Iris lookup"):
            gr.Markdown(
                "## 🌸 Iris row lookup\n"
                "`gr.Interface` and `gr.Blocks` both wrap the same function. "
                "The table below is rendered with Blocks."
            )
            with gr.Row():
                row_input = gr.Number(
                    label="Row index (0–149)",
                    precision=0,
                    minimum=0,
                    maximum=149,
                    value=0,
                )
                row_output = gr.JSON(label="Row data")
            lookup_btn = gr.Button("Look up row", variant="primary")
            lookup_btn.click(get_iris_row, row_input, row_output)
            row_input.submit(get_iris_row, row_input, row_output)

        # ---------------------------- Challenge 3 ---------------------------
        with gr.Tab("3 · Column mean"):
            gr.Markdown("## 📊 Mean of a numeric Iris column")
            with gr.Row():
                column_dropdown = gr.Dropdown(
                    choices=NUMERIC_COLUMNS,
                    value="sepal_length",
                    label="Column",
                )
                mean_button = gr.Button("Calculate mean", variant="primary")
            mean_output = gr.Number(
                label="Mean value",
                precision=4,
                value=calculate_mean("sepal_length"),
            )
            mean_button.click(calculate_mean, column_dropdown, mean_output)

        # ---------------------------- Challenge 4 ---------------------------
        with gr.Tab("4 · Shopping cart"):
            gr.Markdown(
                "## 🛒 Shopping cart with `gr.State`\n"
                "Each browser session has its own cart; every operation updates the "
                "table, the total and the status message."
            )
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### Product catalog")
                    gr.Dataframe(value=CATALOG, interactive=False, label="Products")
                    product_dropdown = gr.Dropdown(
                        choices=list(PRODUCTS), value="Apple", label="Product"
                    )
                    quantity_input = gr.Number(
                        value=1, precision=0, minimum=1, label="Quantity"
                    )
                    add_button = gr.Button("➕ Add to cart", variant="primary")

                with gr.Column(scale=1):
                    gr.Markdown("### Your cart")
                    cart_table = gr.Dataframe(
                        value=pd.DataFrame(columns=CART_COLUMNS),
                        interactive=False,
                        label="Cart contents",
                    )
                    total_output = gr.Number(
                        label="Total (USD)", precision=2, value=0.0
                    )
                    status_output = gr.Markdown("Cart is empty.")

                    gr.Markdown("### Update / remove")
                    manage_dropdown = gr.Dropdown(
                        choices=list(PRODUCTS), value="Apple", label="Product"
                    )
                    manage_quantity = gr.Number(
                        value=1, precision=0, minimum=1, label="New quantity"
                    )
                    with gr.Row():
                        update_button = gr.Button("Update quantity")
                        remove_button = gr.Button("Remove item")
                    clear_button = gr.Button("🧹 Clear cart", variant="stop")

            cart_state = gr.State(empty_cart())
            cart_outputs = [cart_state, cart_table, total_output, status_output]
            add_button.click(
                add_to_cart,
                [product_dropdown, quantity_input, cart_state],
                cart_outputs,
            )
            update_button.click(
                update_quantity,
                [manage_dropdown, manage_quantity, cart_state],
                cart_outputs,
            )
            remove_button.click(
                remove_item,
                [manage_dropdown, cart_state],
                cart_outputs,
            )
            clear_button.click(clear_cart, None, cart_outputs)

        # ---------------------------- Challenge 5 ---------------------------
        with gr.Tab("5 · Chatbot"):
            gr.Markdown(
                "## 💬 Memoryful chatbot\n"
                "The bot reports how many messages the conversation contains."
            )
            chatbot = gr.Chatbot(label="Conversation")
            msg = gr.Textbox(label="Your Message", placeholder="Type a message...")
            clear_chat = gr.ClearButton([msg, chatbot])
            msg.submit(chat_user, [msg, chatbot], [msg, chatbot], queue=False).then(
                chat_bot, chatbot, chatbot
            )

        # ---------------------------- Challenge 6 ---------------------------
        with gr.Tab("6 · Iris plot"):
            gr.Markdown(
                "## 🌸 Live Iris scatter\n"
                "Drag the slider to keep flowers with a minimum sepal length."
            )
            iris_slider = gr.Slider(
                minimum=float(IRIS["sepal_length"].min()),
                maximum=float(IRIS["sepal_length"].max()),
                value=5.0,
                step=0.1,
                label="Minimum sepal length (cm)",
            )
            iris_plot = gr.Plot(value=filter_iris_plot(5.0), label="Iris scatter")
            iris_slider.change(filter_iris_plot, iris_slider, iris_plot)

        # ---------------------------- Challenge 9 ---------------------------
        with gr.Tab("9 · Image filters"):
            gr.Markdown(
                "## 🖼️ Multi-filter image processor\n"
                "Upload an image and combine Pillow filters. Filters are applied in "
                "the order shown, so the result is reproducible."
            )
            with gr.Row():
                with gr.Column():
                    image_input = gr.Image(
                        label="Input image",
                        type="pil",
                        sources=["upload"],
                    )
                    filter_choices = gr.CheckboxGroup(
                        choices=FILTER_CHOICES,
                        value=["Grayscale"],
                        label="Filters (applied in this order)",
                    )
                    apply_button = gr.Button("✨ Apply filters", variant="primary")
                with gr.Column():
                    image_output = gr.Image(
                        label="Filtered output",
                        type="pil",
                        interactive=False,
                    )
            clear_images = gr.ClearButton([image_input, image_output])
            filter_choices.change(
                apply_filters,
                [image_input, filter_choices],
                image_output,
            )
            apply_button.click(
                apply_filters,
                [image_input, filter_choices],
                image_output,
            )

if __name__ == "__main__":
    # PORT is provided by Render/Railway; Hugging Face Spaces uses 7860.
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7860)),
        theme=gr.themes.Soft(),
    )
