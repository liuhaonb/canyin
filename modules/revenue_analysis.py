import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, Tuple
import numpy as np

class RevenueAnalysis:
    def __init__(self, data: pd.DataFrame, stores: pd.DataFrame):
        self.revenue_data = data.copy()
        self.stores = stores.copy()
        self.revenue_data['date'] = pd.to_datetime(self.revenue_data['date'])
        
    def calculate_kpi_revenue(self) -> Dict[str, float]:
        latest_date = self.revenue_data['date'].max()
        latest_data = self.revenue_data[self.revenue_data['date'] == latest_date]
        
        total_revenue = latest_data['actual_revenue'].sum()
        order_count = latest_data['order_count'].sum()
        avg_order_value = total_revenue / order_count if order_count > 0 else 0
        
        previous_date = latest_date - pd.Timedelta(days=1)
        previous_data = self.revenue_data[self.revenue_data['date'] == previous_date]
        
        prev_total = previous_data['actual_revenue'].sum()
        growth_rate = ((total_revenue - prev_total) / prev_total) if prev_total > 0 else 0
        
        return {
            'total_revenue': total_revenue,
            'order_count': order_count,
            'avg_order_value': avg_order_value,
            'growth_rate': growth_rate,
            'latest_date': latest_date.strftime('%Y-%m-%d')
        }
    
    def render_kpi_metrics(self) -> Tuple[go.Figure, go.Figure, go.Figure, go.Figure]:
        kpis = self.calculate_kpi_revenue()
        
        fig_revenue = go.Figure(go.Indicator(
            mode="number+delta",
            value=kpis['total_revenue'],
            number={'prefix': '¥', 'valueformat': ',', 'font': {'size': 36}},
            delta={'reference': kpis['total_revenue'] / (1 + kpis['growth_rate']) if kpis['growth_rate'] != 1 else kpis['total_revenue'],
                   'relative': True,
                   'increasing': {'color': '#2ECC71'},
                   'decreasing': {'color': '#E74C3C'}},
            title={'text': f"今日营收<br><span style='font-size:0.8em;color:gray'>{kpis['latest_date']}</span>"}
        ))
        
        fig_orders = go.Figure(go.Indicator(
            mode="number",
            value=kpis['order_count'],
            number={'valueformat': ',', 'font': {'size': 36}},
            title={'text': "今日订单数"}
        ))
        
        fig_avg_order_value = go.Figure(go.Indicator(
            mode="number",
            value=kpis['avg_order_value'],
            number={'prefix': '¥', 'valueformat': '.2f', 'font': {'size': 36}},
            title={'text': "客单价"}
        ))
        
        fig_growth = go.Figure(go.Indicator(
            mode="delta+number",
            value=kpis['growth_rate'] * 100,
            number={'suffix': '%', 'valueformat': '.1f', 'font': {'size': 36}},
            delta={'reference': 0,
                   'relative': False,
                   'increasing': {'color': '#2ECC71'},
                   'decreasing': {'color': '#E74C3C'}},
            title={'text': "日环比增长"}
        ))
        
        return fig_revenue, fig_orders, fig_avg_order_value, fig_growth
    
    def revenue_trend_chart(self, period: str = '日') -> go.Figure:
        if period == '周':
            daily_revenue = self.revenue_data.resample('W-MON', on='date').agg({
                'actual_revenue': 'sum',
                'order_count': 'sum'
            }).reset_index()
        elif period == '月':
            daily_revenue = self.revenue_data.resample('M', on='date').agg({
                'actual_revenue': 'sum',
                'order_count': 'sum'
            }).reset_index()
        else:
            daily_revenue = self.revenue_data.groupby('date').agg({
                'actual_revenue': 'sum',
                'order_count': 'sum'
            }).reset_index()
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(
                x=daily_revenue['date'],
                y=daily_revenue['actual_revenue'],
                mode='lines+markers',
                name='营收',
                line=dict(color='#3498DB', width=3),
                marker=dict(size=6, color='#3498DB')
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Bar(
                x=daily_revenue['date'],
                y=daily_revenue['order_count'],
                name='订单数',
                opacity=0.6,
                marker_color='#2ECC71'
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title={
                'text': '营收趋势分析',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 20, 'color': '#2C3E50'}
            },
            xaxis_title='日期',
            yaxis_title='营收 (¥)',
            yaxis2_title='订单数',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def store_comparison_chart(self) -> go.Figure:
        store_revenue = self.revenue_data.groupby(['store_name', 'store_type']).agg({
            'actual_revenue': 'sum',
            'order_count': 'sum',
            'avg_order_value': 'mean'
        }).reset_index()
        
        store_revenue = store_revenue.sort_values('actual_revenue', ascending=False)
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('各门店营收对比', '各门店订单数对比'),
            specs=[[{"type": "bar"}, {"type": "bar"}]]
        )
        
        colors = px.colors.qualitative.Set3
        
        fig.add_trace(
            go.Bar(
                x=store_revenue['store_name'],
                y=store_revenue['actual_revenue'],
                text=[f'¥{v:,.0f}' for v in store_revenue['actual_revenue']],
                textposition='auto',
                marker_color=colors[:len(store_revenue)],
                name='营收'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=store_revenue['store_name'],
                y=store_revenue['order_count'],
                text=[f'{v:,.0f}' for v in store_revenue['order_count']],
                textposition='auto',
                marker_color=colors[len(store_revenue):],
                name='订单数'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def dine_in_vs_takeout_chart(self) -> go.Figure:
        daily_data = self.revenue_data.groupby('date').agg({
            'dine_in_revenue': 'sum',
            'takeout_revenue': 'sum'
        }).reset_index()
        
        total_dine_in = daily_data['dine_in_revenue'].sum()
        total_takeout = daily_data['takeout_revenue'].sum()
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "pie"}, {"type": "scatter"}]],
            subplot_titles=('堂食vs外卖营收占比', '堂食外卖营收趋势')
        )
        
        fig.add_trace(
            go.Pie(
                labels=['堂食', '外卖'],
                values=[total_dine_in, total_takeout],
                marker_colors=['#3498DB', '#E67E22'],
                textinfo='label+percent+value',
                textfont={'font': {'size': 14}},
                hole=0.4
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=daily_data['date'],
                y=daily_data['dine_in_revenue'],
                mode='lines',
                name='堂食',
                line=dict(color='#3498DB', width=2)
            ),
            row=1, col=2
        )
        
        fig.add_trace(
            go.Scatter(
                x=daily_data['date'],
                y=daily_data['takeout_revenue'],
                mode='lines',
                name='外卖',
                line=dict(color='#E67E22', width=2)
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            template='plotly_white',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        return fig
    
    def payment_method_chart(self) -> go.Figure:
        payment_data = self.revenue_data.agg({
            'wechat_payment': 'sum',
            'alipay_payment': 'sum',
            'cash_payment': 'sum',
            'stored_value_payment': 'sum'
        }).reset_index()
        
        payment_data.columns = ['payment_method', 'amount']
        payment_data['payment_method'] = [
            '微信支付', '支付宝', '现金', '会员储值'
        ]
        
        fig = px.sunburst(
            payment_data,
            path=['payment_method'],
            values='amount',
            color='payment_method',
            color_discrete_map={
                '微信支付': '#1AAD19',
                '支付宝': '#1677FF',
                '现金': '#FFD700',
                '会员储值': '#E74C3C'
            }
        )
        
        fig.update_layout(
            title={
                'text': '支付方式分布',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def hourly_revenue_chart(self) -> go.Figure:
        hourly_cols = [f'hourly_revenue_{hour:02d}' for hour in range(6, 24)]
        
        hourly_revenue = self.revenue_data[hourly_cols].sum()
        
        def format_hour(col_name):
            parts = col_name.split('_')
            hour_num = int(parts[2])
            return f'{hour_num:02d}:00'
        
        hourly_revenue.index = [format_hour(hour) for hour in hourly_cols]
        hourly_revenue = hourly_revenue.reset_index()
        hourly_revenue.columns = ['hour', 'revenue']
        
        fig = go.Figure()
        
        fig.add_trace(
            go.Bar(
                x=hourly_revenue['hour'],
                y=hourly_revenue['revenue'],
                marker_color=[
                    '#E74C3C' if h in ['11:00', '12:00', '13:00', '17:00', '18:00', '19:00', '20:00'] 
                    else '#3498DB' for h in hourly_revenue['hour']
                ],
                text=[f'¥{v:,.0f}' for v in hourly_revenue['revenue']],
                textposition='auto'
            )
        )
        
        fig.add_shape(
            type='rect',
            xref='x', yref='paper',
            x0='10:30', x1='13:30',
            y0=0, y1=1,
            fillcolor='#FFEAA7',
            opacity=0.3,
            layer='below'
        )
        
        fig.add_shape(
            type='rect',
            xref='x', yref='paper',
            x0='16:30', x1='20:30',
            y0=0, y1=1,
            fillcolor='#FFEAA7',
            opacity=0.3,
            layer='below'
        )
        
        fig.update_layout(
            title={
                'text': '时段营收分布（高亮区域为午市和晚市高峰',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='时段',
            yaxis_title='营收 (¥)',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def member_vs_non_member_chart(self) -> go.Figure:
        daily_member = self.revenue_data.groupby('date').agg({
            'member_revenue': 'sum',
            'non_member_revenue': 'sum'
        }).reset_index()
        
        total_member = daily_member['member_revenue'].sum()
        total_non_member = daily_member['non_member_revenue'].sum()
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "pie"}, {"type": "scatter"}]],
            subplot_titles=('会员vs非会员营收占比', '会员消费趋势')
        )
        
        fig.add_trace(
            go.Pie(
                labels=['会员消费', '非会员消费'],
                values=[total_member, total_non_member],
                marker_colors=['#E74C3C', '#95A5A6'],
                textinfo='label+percent+value',
                textfont={'size': 14},
                hole=0.4
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=daily_member['date'],
                y=daily_member['member_revenue'],
                mode='lines',
                name='会员',
                line=dict(color='#E74C3C', width=2)
            ),
            row=1, col=2
        )
        
        fig.add_trace(
            go.Scatter(
                x=daily_member['date'],
                y=daily_member['non_member_revenue'],
                mode='lines',
                name='非会员',
                line=dict(color='#95A5A6', width=2)
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            template='plotly_white',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        return fig
    
    def render(self):
        st.markdown("""
        <div style='background: linear-gradient(90deg, #1a1a2e 0%, #16213e 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
            <h1 style='color: #00d4ff; text-align: center; font-size: 2.5em; margin: 0;'>📊 营收分析大屏</h1>
            <p style='color: #a0a0a0; text-align: center; margin: 10px 0 0 0;'>实时监控门店营收数据</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        fig_revenue, fig_orders, fig_avg, fig_growth = self.render_kpi_metrics()
        
        with col1:
            st.plotly_chart(fig_revenue, use_container_width=True)
        
        with col2:
            st.plotly_chart(fig_orders, use_container_width=True)
        
        with col3:
            st.plotly_chart(fig_avg, use_container_width=True)
        
        with col4:
            st.plotly_chart(fig_growth, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            period = st.selectbox('选择时间粒度', ['日', '周', '月'], key='revenue_period')
            st.plotly_chart(self.revenue_trend_chart(period), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.store_comparison_chart(), use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.dine_in_vs_takeout_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.payment_method_chart(), use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.hourly_revenue_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.member_vs_non_member_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.subheader('📋 营收数据明细')
        with st.expander("查看详细数据"):
            display_cols = [
                'date', 'store_name', 'total_revenue', 'actual_revenue',
                'dine_in_revenue', 'takeout_revenue', 'order_count',
                'avg_order_value', 'discount_amount'
            ]
            st.dataframe(
                self.revenue_data[display_cols].sort_values('date', ascending=False).head(50),
                use_container_width=True
            )
