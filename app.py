import streamlit as st
import pandas as pd
import math

# --- Item Class ---
class Item:
    def __init__(self, name, cost, value):
        self.name = name
        self.cost = int(cost)
        self.value = value

# --- KNAPSACK (Dynamic Programming) ---
# Adapted from https://www.w3schools.com/dsa/dsa_ref_knapsack.php 
def build_knapsack_table(items, capacity):
    """
    Build the DP Table
    Returns the full table
    """
    n = len(items)

    # FIND THE COMMON FACTOR / GREATEST COMMON DIVISOR
    # We collect all costs + the budget to see if they share a divisor
    all_numbers = [item.cost for item in items] + [capacity]

    scale_factor = math.gcd(*all_numbers)

    scaled_capacity = capacity // scale_factor

    # Create smaller table
    # tab[i][w] stores max value for first i items with budget w * scale_factor

    tab = [[0]*(scaled_capacity + 1) for y in range(n + 1)]

    for i in range(1, n + 1):
        current_wt = items[i-1].cost // scale_factor
        current_val = items[i-1].value

        for w in range(1, scaled_capacity + 1):
            if current_wt <= w:
                include_item = current_val + tab[i-1][w - current_wt]
                exclude_item = tab[i-1][w]
                tab[i][w] = max(include_item, exclude_item)
            else:
                tab[i][w] = tab[i-1][w]

    # The max value is found at tab[n][capacity]
    return tab, scale_factor

def backtrack_knapsack(table, items, capacity, scale_factor):
    """
    Backtrack through the table to find WHICH items were picked
    """
    n = len(items)
    selected_items = []
    w_remaining = capacity // scale_factor

    # Start from bottom-right of the table
    for i in range(n, 0, -1):
        if table[i][w_remaining] != table[i-1][w_remaining]:
            item = items[i-1]
            selected_items.append(item)
            w_remaining -= item.cost // scale_factor

    return selected_items

# --- STREAMLIT UI ---
st.set_page_config(page_title="Student Budget Optimizer", page_icon="💰", layout="wide")

st.title("🎓 Student Budget Optimizer")
st.markdown("""
**Algorithm:** 0/1 Knapsack Problem (Dynamic Programming)  
**Scenario:** Select the optimal set of expenses based on subjective priority.
""")

# Session State to store items list
if 'items_list' not in st.session_state:
    st.session_state.items_list = [Item("Gardenia Bread", 4, 9), Item("Rent", 150, 10)]


# --- SIDEBAR: INPUTS ---
with st.sidebar:
    st.header("1. Define Budget")
    budget_limit = st.number_input("Monthly Allowance (RM)", min_value=10, value=300, step=10)

    st.divider()

    st.header("2. Add Expenses")
    with st.form("add_item_form", clear_on_submit=True):
        name = st.text_input("Item Name (e.g., Rent, Netflix)")
        cost = st.number_input("Cost (RM)", min_value=1, value=50)

        st.write("Subjective Importance (1-10)")
        importance = st.slider("Importance", 1, 10, 5)

        submitted = st.form_submit_button("Add Item")

        if submitted and name:
            new_item = Item(name, cost, importance)
            st.session_state.items_list.append(new_item)
            st.success(f"Added: {name}")

    # Reset Button
    if st.button("Reset All Items", type="primary"):
        st.session_state.items_list = []
        st.rerun()

# --- MAIN PAGE ---
col1, col2 = st.columns([1, 1.2])

# --- CHECKLIST ---
with col1:
    st.subheader("📋 Your Checklist")

    if st.session_state.items_list:
        for i, item in enumerate(st.session_state.items_list):
            # Create a bordered card for each item
            with st.container(border=True):
                c1, c2 = st.columns([5, 1])

                # Left side: Item Details
                with c1:
                    st.markdown(f"**{item.name}**")
                    # Fixed variable names here
                    st.caption(f"💰 RM {item.cost}  |  ⭐ Importance: {item.value}")

                # Right side: Delete Button
                with c2:
                    if st.button("❌", key=f"del_{i}", help="Remove item"):
                        st.session_state.items_list.pop(i)
                        st.rerun()

        st.divider()
        st.caption(f"Total Items: {len(st.session_state.items_list)}")

    else:
        st.info("No items added yet. Use the sidebar to add expenses.")

# --- EXECUTION & RESULTS ---
with col2:
    st.subheader("⚙️ Optimization")

    if st.button("Run Knapsack Algorithm", type="primary"):
        if not st.session_state.items_list:
            st.error("Please add items first!")
        else:
            safe_budget = int(budget_limit)

            # Build Table
            dp_table, scale_factor = build_knapsack_table(st.session_state.items_list, safe_budget)

            # Backtrack
            result_items = backtrack_knapsack(dp_table, st.session_state.items_list, safe_budget, scale_factor)

            # Calculate stats
            total_spent = sum(i.cost for i in result_items)
            total_value = sum(i.value for i in result_items)
            remaining = safe_budget - total_spent

            # --- RESULTS DISPLAY ---
            st.success("✅ Optimization Complete!")

            # Metric Cards
            m1, m2, m3 = st.columns(3)
            m1.metric("Items Selected", len(result_items))
            m2.metric("Total Cost", f"RM {total_spent}")
            m3.metric("Total Value", total_value)

            # Approved List
            st.write("### 🎒 Packed Items (Approved):")
            for item in result_items:
                st.markdown(f"- **{item.name}** (RM {item.cost}) _[Importance: {item.value}]_")

            # Rejected List
            all_names = {i.name for i in st.session_state.items_list}
            selected_names = {i.name for i in result_items}
            rejected = all_names - selected_names

            if rejected:
                st.write("### ❌ Left Behind:")
                for name in rejected:
                    st.markdown(f"- {name}")

            # --- The DP Table ---
            with st.expander("Show Calculation Table (DP Grid)"):
                if scale_factor > 1:
                    st.info(f"⚡ Optimization Applied: All costs shared a common factor of {scale_factor}. The table size was reduced by {scale_factor}x.")

                num_columns = len(dp_table[0])
                column_headers = [i * scale_factor for i in range(num_columns)]

                row_headers = ["(Start)"] + [item.name for item in st.session_state.items_list]

                df_table = pd.DataFrame(dp_table, columns=column_headers, index=row_headers)

                # Display
                st.write("Rows = Items Considered | Columns = Budget Capacity (RM)")
                st.dataframe(df_table)
