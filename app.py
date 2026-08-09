"""
DriveCare — Phase 1 Demo
Linked List (Service History) + Queue (Servicing Line) + Stack (Billing)
"""

import streamlit as st
import pandas as pd
from datetime import datetime

from algorithms.linked_list import ServiceHistoryManager
from algorithms.queue import ServiceQueue
from algorithms.stack import BillingStack
from utils.data_manager import load_csv, save_csv, append_row, get_next_id, delete_rows

st.set_page_config(page_title="DriveCare - Phase 1", page_icon="🔧", layout="wide")


# Session state setup — keeps DSA objects alive across reruns

if "history_manager" not in st.session_state:
    st.session_state.history_manager = ServiceHistoryManager()
    services_df_init = load_csv("services.csv")
    if not services_df_init.empty:
        st.session_state.history_manager.load_from_dataframe(services_df_init)

if "service_queue" not in st.session_state:
    st.session_state.service_queue = ServiceQueue()

if "billing_stacks" not in st.session_state:
    st.session_state.billing_stacks = {}  # service_id -> BillingStack

# Sidebar navigation
st.sidebar.title("🔧 DriveCare")
st.sidebar.caption("Phase 1 — Linked List, Queue, Stack")
page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Customer & Vehicle", "Service Queue", "Service History", "Billing"],
    format_func=lambda p: {
        "Dashboard": "🏠 Dashboard",
        "Customer & Vehicle": "👤 Customer & Vehicle",
        "Service Queue": "🚗 Service Queue",
        "Service History": "📜 Service History",
        "Billing": "💰 Billing",
    }[p],
)

customers_df = load_csv("customers.csv")
vehicles_df = load_csv("vehicles.csv")
services_df = load_csv("services.csv")
billing_df = load_csv("billing.csv")


# DASHBOARD
if page == "Dashboard":
    st.title("DriveCare Dashboard")
    st.caption("Car Service Center Management System — Phase 1")

    num_customers = 0 if customers_df is None or customers_df.empty else len(customers_df)
    num_vehicles = 0 if vehicles_df is None or vehicles_df.empty else len(vehicles_df)
    num_services = 0 if services_df is None or services_df.empty else len(services_df)
    queue_size = st.session_state.service_queue.size()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Customers", num_customers)
    col2.metric("Total Vehicles", num_vehicles)
    col3.metric("Vehicles in Queue", queue_size)
    col4.metric("Total Services Logged", num_services)

    st.divider()
    st.subheader("How each Data Structure is used")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("#### Linked List")
        st.write("Stores each customer's service history. New records are inserted at the head — O(1) insertion, newest first automatically.")
    with c2:
        st.markdown("#### Queue (FIFO)")
        st.write("Vehicles wait their turn for servicing in arrival order. Enqueue and dequeue are both O(1).")
    with c3:
        st.markdown("#### Stack (LIFO)")
        st.write("Billing is built as line items on a stack, so the last item added can be undone instantly — O(1) push/pop.")

    st.divider()
    st.subheader("Recent Activity")

    if queue_size > 0:
        next_up = st.session_state.service_queue.peek()
        st.info(f"🟢 Next in queue: **{next_up['reg_number']}** ({next_up['customer_name']}) — {next_up['service_type']}")
    else:
        st.caption("No vehicles currently waiting in the queue.")

    if num_services > 0:
        recent = services_df.tail(3).iloc[::-1]
        for _, row in recent.iterrows():
            st.write(f"• Service **{row['service_id']}** — {row['service_type']} — status: *{row['status']}*")
    else:
        st.caption("No services logged yet. Head to Service Queue to get started.")

# CUSTOMER & VEHICLE REGISTRATION
elif page == "Customer & Vehicle":
    st.title("Customer & Vehicle Registration")

    tab1, tab2, tab3, tab4 = st.tabs(["Register Customer", "Register Vehicle", "Remove Entry", "Edit Customer"])

    with tab1:
        with st.form("customer_form", clear_on_submit=True):
            name = st.text_input("Customer Name")
            phone = st.text_input("Phone")
            email = st.text_input("Email")
            address = st.text_input("Address")
            submitted = st.form_submit_button("Register Customer", use_container_width=True)
            if submitted:
                if name and phone:
                    new_id = get_next_id("customers.csv", "C", "customer_id")
                    append_row("customers.csv", {
                        "customer_id": new_id, "name": name, "phone": phone,
                        "email": email, "address": address
                    })
                    st.session_state["toast_msg"] = f"✅ Customer **{name}** registered (ID: {new_id})"
                    st.rerun()
                else:
                    st.error("Name and Phone are required.")
 
    with tab2:
        if customers_df.empty:
            st.warning("Register a customer first.")
        else:
            with st.form("vehicle_form", clear_on_submit=True):
                cust_choice = st.selectbox(
                    "Owner",
                    customers_df["customer_id"] + " - " + customers_df["name"]
                )
                make = st.text_input("Make (e.g. Maruti Suzuki)")
                model = st.text_input("Model (e.g. Swift)")
                reg_number = st.text_input("Registration Number")
                vtype = st.selectbox("Vehicle Type", ["Hatchback", "Sedan", "SUV", "Bike"])
                submitted = st.form_submit_button("Register Vehicle", use_container_width=True)
                if submitted:
                    if make and model and reg_number:
                        new_id = get_next_id("vehicles.csv", "V", "vehicle_id")
                        cust_id = cust_choice.split(" - ")[0]
                        append_row("vehicles.csv", {
                            "vehicle_id": new_id, "customer_id": cust_id, "make": make,
                            "model": model, "reg_number": reg_number, "vehicle_type": vtype
                        })
                        st.session_state["toast_msg"] = f"✅ Vehicle **{reg_number}** registered (ID: {new_id})"
                        st.rerun()
                    else:
                        st.error("Make, Model, and Registration Number are required.")
 
    with tab3:
        st.subheader("Remove a Customer or Vehicle")
        st.caption("Select what you want to remove. Removing a customer also removes all their vehicles.")

        delete_type = st.radio(
            "What do you want to remove?",
            ["Vehicle only", "Customer (and all their vehicles)"],
            horizontal=True,
            key="delete_type_radio",
        )

        st.write("")  # small spacing

        # -----------------------------------------------------
        # DELETE VEHICLE ONLY
        # -----------------------------------------------------
        if delete_type == "Vehicle only":
            if vehicles_df.empty:
                st.info("No vehicles to remove yet.")
            else:
                vehicle_choice = st.selectbox(
                    "Select Vehicle to Remove",
                    vehicles_df["vehicle_id"] + " - " + vehicles_df["reg_number"] + " (" + vehicles_df["make"] + " " + vehicles_df["model"] + ")",
                    key="delete_vehicle_select",
                )
                vehicle_id = vehicle_choice.split(" - ")[0]
                vrow = vehicles_df[vehicles_df["vehicle_id"] == vehicle_id].iloc[0]

                # Show impact preview
                linked_services = services_df[services_df["vehicle_id"] == vehicle_id] if not services_df.empty else pd.DataFrame()

                with st.container(border=True):
                    st.markdown(f"**Vehicle to remove:** {vrow['reg_number']} — {vrow['make']} {vrow['model']}")
                    if not linked_services.empty:
                        st.warning(f"⚠️ This vehicle has **{len(linked_services)}** service record(s). Their history will remain but will no longer link to an active vehicle.")
                    else:
                        st.caption("No service history linked to this vehicle.")

                confirm_vehicle = st.checkbox(f"I understand, remove vehicle **{vrow['reg_number']}** permanently", key="confirm_delete_vehicle")
                if st.button("🗑️ Remove Vehicle", type="primary", disabled=not confirm_vehicle, use_container_width=True):
                    removed = delete_rows("vehicles.csv", "vehicle_id", vehicle_id)
                    if removed:
                        st.session_state["toast_msg"] = f"🗑️ Vehicle **{vrow['reg_number']}** removed"
                    st.rerun()

        # -----------------------------------------------------
        # DELETE CUSTOMER (+ CASCADING VEHICLES)
        # -----------------------------------------------------
        else:
            if customers_df.empty:
                st.info("No customers to remove yet.")
            else:
                cust_choice = st.selectbox(
                    "Select Customer to Remove",
                    customers_df["customer_id"] + " - " + customers_df["name"],
                    key="delete_customer_select",
                )
                cust_id = cust_choice.split(" - ")[0]
                crow = customers_df[customers_df["customer_id"] == cust_id].iloc[0]

                # Show impact preview — cascading effect
                linked_vehicles = vehicles_df[vehicles_df["customer_id"] == cust_id] if not vehicles_df.empty else pd.DataFrame()
                linked_services = services_df[services_df["customer_id"] == cust_id] if not services_df.empty else pd.DataFrame()

                with st.container(border=True):
                    st.markdown(f"**Customer to remove:** {crow['name']} ({crow['phone']})")
                    if not linked_vehicles.empty:
                        st.warning(f"⚠️ This will also remove **{len(linked_vehicles)}** vehicle(s) belonging to this customer:")
                        for _, v in linked_vehicles.iterrows():
                            st.markdown(f"　• {v['reg_number']} — {v['make']} {v['model']}")
                    else:
                        st.caption("No vehicles linked to this customer.")
                    if not linked_services.empty:
                        st.warning(f"⚠️ This customer has **{len(linked_services)}** service record(s). Their history will be kept but orphaned.")

                confirm_customer = st.checkbox(f"I understand, remove **{crow['name']}** and all their vehicles permanently", key="confirm_delete_customer")
                if st.button("🗑️ Remove Customer", type="primary", disabled=not confirm_customer, use_container_width=True):
                    removed_vehicles = delete_rows("vehicles.csv", "customer_id", cust_id)
                    removed_customer = delete_rows("customers.csv", "customer_id", cust_id)
                    if removed_customer:
                        msg = f"🗑️ Customer **{crow['name']}** removed"
                        if removed_vehicles:
                            msg += f" along with {removed_vehicles} vehicle(s)"
                        st.session_state["toast_msg"] = msg
                    st.rerun()

    with tab4:
        st.subheader("Edit Customer Details")
        st.caption("Update a customer's contact details in place — no need to delete and re-add them.")

        if customers_df.empty:
            st.info("No customers to edit yet.")
        else:
            edit_choice = st.selectbox(
                "Select Customer to Edit",
                customers_df["customer_id"] + " - " + customers_df["name"],
                key="edit_customer_select",
            )
            edit_id = edit_choice.split(" - ")[0]
            current = customers_df[customers_df["customer_id"] == edit_id].iloc[0]

            with st.form("edit_customer_form"):
                new_name = st.text_input("Name", value=current["name"])
                new_phone = st.text_input("Phone", value=current["phone"])
                new_email = st.text_input("Email", value=current["email"] if pd.notna(current["email"]) else "")
                new_address = st.text_input("Address", value=current["address"] if pd.notna(current["address"]) else "")
                save_submitted = st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True)

                if save_submitted:
                    if new_name and new_phone:
                        # Load full table, force text columns to string dtype
                        # (pandas can infer phone/address as int/float if a column
                        # looked numeric on the last save, which breaks .loc writes
                        # of new string values — cast defensively before editing)
                        full_df = load_csv("customers.csv")
                        for col in ["name", "phone", "email", "address"]:
                            full_df[col] = full_df[col].astype(str)

                        row_index = full_df[full_df["customer_id"] == edit_id].index[0]
                        full_df.loc[row_index, "name"] = new_name
                        full_df.loc[row_index, "phone"] = new_phone
                        full_df.loc[row_index, "email"] = new_email
                        full_df.loc[row_index, "address"] = new_address
                        save_csv(full_df, "customers.csv")

                        st.session_state["toast_msg"] = f"✏️ Updated details for **{new_name}**"
                        st.rerun()
                    else:
                        st.error("Name and Phone are required.")



    st.divider()
    col1, col2 = st.columns(2)
    col1.subheader(f"Customers ({len(customers_df)})")
    col1.dataframe(customers_df, use_container_width=True, hide_index=True)
    col2.subheader(f"Vehicles ({len(vehicles_df)})")
    col2.dataframe(vehicles_df, use_container_width=True, hide_index=True)


# SERVICE QUEUE (QUEUE DSA)
elif page == "Service Queue":
    st.title("Vehicle Servicing Queue")
    st.caption("FIFO — first vehicle in line gets served first")

    if vehicles_df.empty:
        st.warning("Register a vehicle first.")
    else:
        with st.form("enqueue_form", clear_on_submit=True):
            vehicle_choice = st.selectbox(
                "Select Vehicle",
                vehicles_df["vehicle_id"] + " - " + vehicles_df["reg_number"]
            )
            service_type = st.selectbox(
                "Service Type",
                ["Oil Change", "Brake Inspection", "Engine Repair", "Wheel Alignment", "General Checkup"]
            )
            submitted = st.form_submit_button("➕ Enqueue Vehicle", use_container_width=True)
            if submitted:
                vehicle_id = vehicle_choice.split(" - ")[0]
                vrow = vehicles_df[vehicles_df["vehicle_id"] == vehicle_id].iloc[0]
                crow = customers_df[customers_df["customer_id"] == vrow["customer_id"]].iloc[0]
                st.session_state.service_queue.enqueue(
                    vehicle_id=vehicle_id,
                    customer_id=vrow["customer_id"],
                    customer_name=crow["name"],
                    reg_number=vrow["reg_number"],
                    service_type=service_type,
                )
                st.session_state["toast_msg"] = f"➕ **{vrow['reg_number']}** added to queue at position #{st.session_state.service_queue.size()}"
                st.rerun()

    st.divider()
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader(f"Current Queue ({st.session_state.service_queue.size()} waiting)")
        queue_items = st.session_state.service_queue.get_all()
        if queue_items:
            for i, item in enumerate(queue_items):
                if i == 0:
                    with st.container(border=True):
                        st.markdown(f"🟢 **NEXT UP** — {item['reg_number']} ({item['customer_name']})")
                        st.caption(f"{item['service_type']} · queued at {item['queued_at']}")
                else:
                    st.markdown(
                        f"**#{i+1}** — {item['reg_number']} ({item['customer_name']}) "
                        f"→ *{item['service_type']}* — queued at {item['queued_at']}"
                    )
        else:
            st.info("Queue is empty. Add a vehicle above.")

    with col2:
        st.subheader("Process Next")
        st.caption("Removes the vehicle that has waited longest (FIFO) and starts its service.")
        if st.button("🔧 Dequeue & Start Service", use_container_width=True, type="primary"):
            served = st.session_state.service_queue.dequeue()
            if served:
                service_id = get_next_id("services.csv", "S", "service_id")
                append_row("services.csv", {
                    "service_id": service_id, "vehicle_id": served["vehicle_id"],
                    "customer_id": served["customer_id"], "service_type": served["service_type"],
                    "description": f"{served['service_type']} for {served['reg_number']}",
                    "status": "In Progress",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "cost": 0
                })
                st.session_state.history_manager.add_service(
                    customer_id=served["customer_id"], service_id=service_id,
                    vehicle_id=served["vehicle_id"], service_type=served["service_type"],
                    description=f"{served['service_type']} for {served['reg_number']}",
                    cost=0, status="In Progress"
                )
                st.session_state["toast_msg"] = f"🔧 Now servicing **{served['reg_number']}** — Service ID {service_id}"
                st.rerun()
            else:
                st.session_state["toast_msg"] = "⚠️ Queue is already empty."
                st.rerun()


# SERVICE HISTORY (LINKED LIST DSA)
elif page == "Service History":
    st.title("Customer Service History")
    st.caption("Linked List — newest service shown first, O(1) insertion")

    if customers_df.empty:
        st.warning("No customers registered yet.")
    else:
        cust_choice = st.selectbox(
            "Select Customer",
            customers_df["customer_id"] + " - " + customers_df["name"]
        )
        cust_id = cust_choice.split(" - ")[0]

        history = st.session_state.history_manager.get_history(cust_id)

        if history:
            st.subheader(f"History for {cust_choice} ({len(history)} records)")
            for record in history:
                status_icon = {"Completed": "✅", "In Progress": "🔧", "Pending": "⏳"}.get(record["status"], "•")
                with st.container(border=True):
                    c1, c2, c3 = st.columns([3, 2, 2])
                    c1.markdown(f"**{record['service_type']}**")
                    c1.caption(record["description"])
                    c2.markdown(f"{status_icon} {record['status']}")
                    c2.caption(record["timestamp"])
                    c3.markdown(f"₹{record['cost']}")
                    c3.caption(f"ID: {record['service_id']}")
        else:
            st.info("No service history for this customer yet. Queue and service a vehicle first.")


# BILLING (STACK DSA)
elif page == "Billing":
    st.title("Billing")
    st.caption("Stack — most recent line item can be undone instantly, LIFO")

    if services_df.empty:
        st.warning("No services recorded yet. Dequeue a vehicle from Service Queue first.")
    else:
        service_choice = st.selectbox(
            "Select Service to Bill",
            services_df["service_id"] + " - " + services_df["service_type"]
        )
        service_id = service_choice.split(" - ")[0]
        srow = services_df[services_df["service_id"] == service_id].iloc[0]

        if service_id not in st.session_state.billing_stacks:
            st.session_state.billing_stacks[service_id] = BillingStack(srow["customer_id"], service_id)

        stack = st.session_state.billing_stacks[service_id]

        col1, col2 = st.columns([1, 1])
        with col1:
            st.subheader("Add Line Item")
            with st.form("push_item_form", clear_on_submit=True):
                item_name = st.text_input("Item description")
                amount = st.number_input("Amount (₹)", min_value=0, step=50)
                push_submitted = st.form_submit_button("➕ Push to Bill", use_container_width=True)
                if push_submitted:
                    if item_name and amount > 0:
                        stack.push(item_name, amount)
                        st.session_state["toast_msg"] = f"➕ Added **{item_name}** (₹{amount}) to bill"
                        st.rerun()
                    else:
                        st.error("Enter an item description and an amount greater than 0.")

            st.divider()
            st.subheader("Apply Discount")
            with st.form("discount_form", clear_on_submit=True):
                disc_reason = st.text_input("Discount reason", value="Loyalty Discount")
                disc_amount = st.number_input("Discount (₹)", min_value=0, step=50)
                disc_submitted = st.form_submit_button("🏷️ Apply Discount", use_container_width=True)
                if disc_submitted:
                    if disc_amount > 0:
                        stack.apply_discount(disc_amount, disc_reason)
                        st.session_state["toast_msg"] = f"🏷️ Discount applied: **{disc_reason}** (-₹{disc_amount})"
                        st.rerun()
                    else:
                        st.error("Enter a discount amount greater than 0.")

            if st.button("↩️ Undo Last Item", type="secondary", use_container_width=True):
                removed = stack.pop()
                if removed:
                    st.session_state["toast_msg"] = f"↩️ Removed **{removed['item']}** (₹{abs(removed['amount'])})"
                else:
                    st.session_state["toast_msg"] = "⚠️ Nothing to undo — bill is empty."
                st.rerun()

        with col2:
            st.subheader("Bill Breakdown (top = most recent)")
            items = stack.get_items()
            if items:
                for entry in items:
                    color = "red" if entry["type"] == "discount" else "green"
                    st.markdown(f":{color}[{entry['item']}: ₹{abs(entry['amount'])}]")
            else:
                st.info("No items on the bill yet. Add one on the left.")

            st.divider()
            total = stack.calculate_total()
            st.metric("Total Amount", f"₹{total}")

            if st.button("✅ Finalize Bill", type="primary", use_container_width=True, disabled=(len(items) == 0)):
                for entry in stack.get_items():
                    append_row("billing.csv", {
                        "bill_id": get_next_id("billing.csv", "B", "bill_id"),
                        "service_id": service_id, "customer_id": srow["customer_id"],
                        "item": entry["item"], "amount": entry["amount"],
                        "type": entry["type"], "timestamp": entry["timestamp"]
                    })
                st.session_state.history_manager.update_status(srow["customer_id"], service_id, "Completed")
                st.session_state["toast_msg"] = f"✅ Bill finalized for {service_id} — Total ₹{total}"
                st.rerun()


# Toast notification: shows for a few seconds after any action
if "toast_msg" in st.session_state:
    st.toast(st.session_state["toast_msg"], icon="🔧")
    del st.session_state["toast_msg"]
