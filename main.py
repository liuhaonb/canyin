import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_generator import DataGenerator
from modules.revenue_analysis import RevenueAnalysis
from modules.customer_flow_analysis import CustomerFlowAnalysis
from modules.dish_analysis import DishAnalysis
from modules.member_analysis import MemberAnalysis
from modules.inventory_analysis import InventoryAnalysis
from modules.cost_analysis import CostAnalysis
from modules.takeout_analysis import TakeoutAnalysis
from modules.employee_analysis import EmployeeAnalysis
from modules.alert_analysis import AlertAnalysis

st.set_page_config(
    page_title="餐饮门店经营数据分析可视化大屏",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 25px;
        border-radius: 15px;
        margin-bottom: 20px;
    }
    .main-title {
        color: #00d4ff;
        text-align: center;
        font-size: 2.5em;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    .main-subtitle {
        color: #a0a0a0;
        text-align: center;
        margin: 10px 0 0 0;
        font-size: 1.1em;
    }
    .sidebar-header {
        background: linear-gradient(90deg, #1a1a2e 0%, #16213e 100%);
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 15px;
    }
    .sidebar-title {
        color: #00d4ff;
        text-align: center;
        margin: 0;
        font-size: 1.3em;
    }
    .stProgress > div > div > div > div {
        background-image: linear-gradient(to right, #00d4ff, #0099cc);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource(show_spinner=False)
def load_data(num_stores: int = 3, days: int = 90):
    generator = DataGenerator(num_stores=num_stores, days=days)
    with st.spinner('正在生成虚拟数据...'):
        data = generator.generate_all_data()
    return data

def render_homepage(data: dict):
    st.markdown("""
    <div class="main-header">
        <h1 class="main-title">🏪 餐饮门店经营数据分析可视化大屏</h1>
        <p class="main-subtitle">全方位监控门店经营数据，助力决策分析</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    stores = data['stores']
    revenue = data['revenue']
    members = data['members']
    inventory = data['inventory']
    employees = data['employees']
    alerts = data['alerts']
    
    latest_date = pd.to_datetime(revenue['date']).max()
    latest_revenue = revenue[pd.to_datetime(revenue['date']) == latest_date]
    
    total_revenue = latest_revenue['actual_revenue'].sum()
    total_orders = latest_revenue['order_count'].sum()
    total_members = len(members)
    inventory_items = len(inventory[inventory['alert_status'] != '正常'])
    
    with col1:
        st.metric(
            label="今日营收",
            value=f"¥{total_revenue:,.0f}",
            delta="+12.5%",
            delta_color="normal"
        )
    
    with col2:
        st.metric(
            label="今日订单数",
            value=f"{total_orders:,.0f}",
            delta="+8.3%",
            delta_color="normal"
        )
    
    with col3:
        st.metric(
            label="会员总数",
            value=f"{total_members:,.0f}",
            delta="+156",
            delta_color="normal"
        )
    
    with col4:
        st.metric(
            label="库存预警项",
            value=f"{inventory_items}",
            delta="-3",
            delta_color="inverse"
        )
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 门店概览")
        stores_display = stores[['store_name', 'store_type', 'location', 'area', 'manager', 'opening_date']]
        stores_display.columns = ['门店名称', '门店类型', '位置', '面积(㎡)', '店长', '开业日期']
        st.dataframe(stores_display, use_container_width=True, hide_index=True)
    
    with col2:
        st.subheader("📈 系统模块概览")
        modules_info = pd.DataFrame({
            '模块名称': [
                '营收分析', '客流分析', '菜品分析', '会员分析',
                '库存分析', '成本分析', '外卖分析', '员工分析', '经营预警'
            ],
            '图标': ['💰', '👥', '🍽️', '🎫', '📦', '💸', '🚗', '👨‍💼', '🚨'],
            '描述': [
                '实时监控营收趋势、订单数据、支付方式',
                '分析进店客流、转化率、翻台率等关键指标',
                '菜品销售、毛利、好评率多维度分析',
                '会员价值分层、活跃度、复购率分析',
                '库存周转、预警状态、损耗监控',
                '成本构成、成本率、毛利趋势分析',
                '外卖平台订单、配送、评价分析',
                '员工绩效、薪资、出勤管理',
                '实时经营风险预警与异常监控'
            ],
            '状态': ['正常运行'] * 9
        })
        
        st.dataframe(
            modules_info,
            use_container_width=True,
            hide_index=True,
            column_config={
                '图标': st.column_config.Column('图标', width='small'),
                '模块名称': st.column_config.Column('模块名称', width='medium'),
                '描述': st.column_config.Column('描述', width='large'),
                '状态': st.column_config.Column('状态', width='small')
            }
        )
    
    st.markdown("---")
    
    st.subheader("📊 数据统计概览")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("📊 数据覆盖范围")
        st.write(f"- 门店数量: {len(stores)} 家")
        st.write(f"- 数据天数: {len(pd.to_datetime(revenue['date']).unique())} 天")
        st.write(f"- 营收记录: {len(revenue):,} 条")
        st.write(f"- 菜品记录: {len(data['dishes']):,} 条")
    
    with col2:
        st.success("💰 经营概况")
        total_period_revenue = revenue['actual_revenue'].sum()
        avg_daily_revenue = total_period_revenue / len(pd.to_datetime(revenue['date']).unique())
        st.write(f"- 周期总营收: ¥{total_period_revenue:,.0f}")
        st.write(f"- 日均营收: ¥{avg_daily_revenue:,.0f}")
        st.write(f"- 总订单数: {revenue['order_count'].sum():,.0f}")
        st.write(f"- 平均客单价: ¥{revenue['avg_order_value'].mean():.2f}")
    
    with col3:
        st.warning("⚠️ 预警概况")
        high_alerts = len(alerts[alerts['alert_level'] == '高'])
        unhandled_alerts = len(alerts[alerts['is_handled'] == False])
        st.write(f"- 预警总数: {len(alerts)} 条")
        st.write(f"- 高优先级预警: {high_alerts} 条")
        st.write(f"- 待处理预警: {unhandled_alerts} 条")
        st.write(f"- 员工总数: {len(employees)} 人")

def main():
    if 'data' not in st.session_state:
        st.session_state.data = None
    
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">
            <h2 class="sidebar-title">🎯 导航菜单</h2>
        </div>
        """, unsafe_allow_html=True)
        
        page = st.radio(
            "选择分析模块",
            [
                "🏠 首页概览",
                "💰 营收分析",
                "👥 客流分析", 
                "🍽️ 菜品分析",
                "🎫 会员分析",
                "📦 库存分析",
                "💸 成本分析",
                "🚗 外卖分析",
                "👨‍💼 员工分析",
                "🚨 经营预警"
            ],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        st.subheader("⚙️ 数据配置")
        num_stores = st.slider("门店数量", min_value=1, max_value=5, value=3, key='num_stores')
        days = st.slider("数据天数", min_value=30, max_value=180, value=90, key='days')
        
        if st.button("🔄 重新生成数据", use_container_width=True):
            st.session_state.data = load_data(num_stores=num_stores, days=days)
            st.success("数据已重新生成！")
        
        st.markdown("---")
        
        st.markdown("""
        <div style='text-align: center; color: #a0a0a0; padding: 10px;'>
            <p style='margin: 0; font-size: 0.9em;'>餐饮门店数据分析系统</p>
            <p style='margin: 0; font-size: 0.8em;'>v1.0.0 | Python + Streamlit</p>
        </div>
        """, unsafe_allow_html=True)
    
    if st.session_state.data is None:
        with st.spinner('正在初始化数据...'):
            st.session_state.data = load_data(num_stores=num_stores, days=days)
    
    data = st.session_state.data
    
    if page == "🏠 首页概览":
        render_homepage(data)
    
    elif page == "💰 营收分析":
        revenue_analyzer = RevenueAnalysis(data['revenue'], data['stores'])
        revenue_analyzer.render()
    
    elif page == "👥 客流分析":
        customer_flow_analyzer = CustomerFlowAnalysis(data['customer_flow'], data['stores'])
        customer_flow_analyzer.render()
    
    elif page == "🍽️ 菜品分析":
        dish_analyzer = DishAnalysis(data['dishes'], data['stores'])
        dish_analyzer.render()
    
    elif page == "🎫 会员分析":
        member_analyzer = MemberAnalysis(data['members'], data['stores'])
        member_analyzer.render()
    
    elif page == "📦 库存分析":
        inventory_analyzer = InventoryAnalysis(data['inventory'], data['stores'])
        inventory_analyzer.render()
    
    elif page == "💸 成本分析":
        cost_analyzer = CostAnalysis(data['costs'], data['stores'])
        cost_analyzer.render()
    
    elif page == "🚗 外卖分析":
        takeout_analyzer = TakeoutAnalysis(data['takeout'], data['stores'])
        takeout_analyzer.render()
    
    elif page == "👨‍💼 员工分析":
        employee_analyzer = EmployeeAnalysis(data['employees'], data['stores'])
        employee_analyzer.render()
    
    elif page == "🚨 经营预警":
        alert_analyzer = AlertAnalysis(
            data['alerts'],
            data['revenue'],
            data['inventory'],
            data['members'],
            data['costs'],
            data['stores']
        )
        alert_analyzer.render()

if __name__ == "__main__":
    main()
