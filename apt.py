import streamlit as st
import pandas as pd
import os
from datetime import datetime

# --- ตั้งค่าหน้าเว็บ ---
st.set_page_config(
    page_title="Lost & Found Hub",
    page_icon="🔍",
    layout="centered"
)

# --- ชื่อไฟล์สำหรับเก็บข้อมูล (แบบง่ายใช้ CSV) ---
DATA_FILE = "lost_found_data.csv"

# --- ฟังก์ชันโหลดข้อมูล ---
def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        # ถ้ายังไม่มีไฟล์ ให้สร้าง DataFrame เปล่า
        return pd.DataFrame(columns=[
            "ID", "Type", "Item Name", "Description", 
            "Location", "Contact", "Date", "Status"
        ])

# --- ฟังก์ชันบันทึกข้อมูล ---
def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# --- ส่วนหัวของเว็บ ---
st.title("🔍 ศูนย์รวมแจ้งของหาย - เก็บได้")
st.markdown("---")

# --- โหลดข้อมูลปัจจุบัน ---
df = load_data()

# --- เมนู Sidebar ---
menu = st.sidebar.selectbox(
    "เมนูหลัก",
    ["🏠 หน้าแรก / รายการทั้งหมด", "📢 แจ้งของหาย (Lost)", "🤝 แจ้งเก็บได้ (Found)"]
)

# ==========================================
# 1. หน้าแจ้งของหาย (Report Lost)
# ==========================================
if menu == "📢 แจ้งของหาย (Lost)":
    st.header("📢 แบบฟอร์มแจ้งของหาย")
    
    with st.form("lost_form", clear_on_submit=True):
        item_name = st.text_input("ชื่อสิ่งของ (เช่น กระเป๋าสตางค์, กุญแจรถ)")
        description = st.text_area("รายละเอียด (สี, จุดเด่น, แบรนด์)")
        location = st.text_input("สถานที่ที่คาดว่าหาย")
        contact = st.text_input("ช่องทางติดต่อกลับ (เบอร์โทร / Line)")
        
        submitted = st.form_submit_button("บันทึกข้อมูล")
        
        if submitted:
            if item_name and contact:
                new_data = {
                    "ID": len(df) + 1,
                    "Type": "Lost",
                    "Item Name": item_name,
                    "Description": description,
                    "Location": location,
                    "Contact": contact,
                    "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "Status": "Active"
                }
                # เพิ่มข้อมูลใหม่
                df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
                save_data(df)
                st.success("✅ บันทึกข้อมูลการแจ้งของหายเรียบร้อยแล้ว!")
            else:
                st.error("⚠️ กรุณากรอก 'ชื่อสิ่งของ' และ 'ช่องทางติดต่อ'")

# ==========================================
# 2. หน้าแจ้งเก็บได้ (Report Found)
# ==========================================
elif menu == "🤝 แจ้งเก็บได้ (Found)":
    st.header("🤝 แบบฟอร์มแจ้งเก็บของได้")
    st.info("ขอบคุณที่คุณเป็นพลเมืองดี!")
    
    with st.form("found_form", clear_on_submit=True):
        item_name = st.text_input("สิ่งของที่เก็บได้")
        description = st.text_area("รายละเอียด (สี, จุดเด่น)")
        location = st.text_input("สถานที่ที่พบ")
        contact = st.text_input("ช่องทางติดต่อผู้พบ (เบอร์โทร / Line)")
        
        submitted = st.form_submit_button("บันทึกข้อมูล")
        
        if submitted:
            if item_name and contact:
                new_data = {
                    "ID": len(df) + 1,
                    "Type": "Found",
                    "Item Name": item_name,
                    "Description": description,
                    "Location": location,
                    "Contact": contact,
                    "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "Status": "Active"
                }
                df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
                save_data(df)
                st.success("✅ บันทึกข้อมูลการพบของเรียบร้อยแล้ว!")
            else:
                st.error("⚠️ กรุณากรอก 'สิ่งของที่เก็บได้' และ 'ช่องทางติดต่อ'")

# ==========================================
# 3. หน้าแรก / แสดงรายการ (Home / View)
# ==========================================
elif menu == "🏠 หน้าแรก / รายการทั้งหมด":
    st.subheader("📋 รายการแจ้งล่าสุด")
    
    # ตัวกรองข้อมูล (Filter)
    col1, col2 = st.columns(2)
    with col1:
        filter_type = st.selectbox("เลือกประเภท", ["ทั้งหมด", "Lost", "Found"])
    with col2:
        search_term = st.text_input("🔍 ค้นหา (ชื่อสิ่งของ หรือ สถานที่)")

    # การกรองข้อมูล
    display_df = df.copy()
    
    if filter_type != "ทั้งหมด":
        display_df = display_df[display_df["Type"] == filter_type]
    
    if search_term:
        display_df = display_df[
            display_df["Item Name"].str.contains(search_term, case=False) |
            display_df["Location"].str.contains(search_term, case=False)
        ]

    # แสดงผลข้อมูลแบบตาราง
    if not display_df.empty:
        # เรียงลำดับเอาอันใหม่สุดขึ้นก่อน
        display_df = display_df.sort_values(by="ID", ascending=False)
        
        for index, row in display_df.iterrows():
            # กำหนดสีการ์ดตามประเภท
            card_color = "🔴 ของหาย (LOST)" if row['Type'] == 'Lost' else "🟢 เก็บได้ (FOUND)"
            
            with st.container():
                st.markdown(f"### {card_color}: {row['Item Name']}")
                st.write(f"**📍 สถานที่:** {row['Location']}")
                st.write(f"**📝 รายละเอียด:** {row['Description']}")
                st.write(f"**📞 ติดต่อ:** {row['Contact']}")
                st.caption(f"📅 วันที่แจ้ง: {row['Date']}")
                st.markdown("---")
    else:
        st.info("ยังไม่มีรายการแจ้งเข้ามา หรือไม่พบข้อมูลที่ค้นหา")

# --- Footer ---
st.sidebar.markdown("---")
st.sidebar.caption("พัฒนาด้วย Python & Streamlit 🐍")
