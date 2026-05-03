import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime

class AlertAnalysis:
    def __init__(self, alert_data: pd.DataFrame, revenue_data: pd.DataFrame, 
                 inventory_data: pd.DataFrame, member_data: pd.DataFrame,
                 cost_data: pd.DataFrame, stores: pd.DataFrame):
        self.alert_data = alert_data.copy()
        self.revenue_data = revenue_data.copy()
        self.inventory_data = inventory_data.copy()
        self.member_data = member_data.copy()
        self.cost_data = cost_data.copy()
        self.stores = stores.copy()
        
        if 'alert_time' in self.alert_data.columns:
            self.alert_data['alert_time'] = pd.to_datetime(self.alert_data['alert_time'])
        if 'handle_time' in self.alert_data.columns:
            self.alert_data['handle_time'] = pd.to_datetime(self.alert_data['handle_time'])
        if 'date' in self.revenue_data.columns:
            self.revenue_data['date'] = pd.to_datetime(self.revenue_data['date'])
        if 'date' in self.inventory_data.columns:
            self.inventory_data['date'] = pd.to_datetime(self.inventory_data['date'])
        if 'date' in self.cost_data.columns:
            self.cost_data['date'] = pd.to_datetime(self.cost_data['date'])
        
    def generate_real_time_alerts(self) -> pd.DataFrame:
        alerts = []
        
        latest_date = self.revenue_data['date'].max()
        previous_date = latest_date - pd.Timedelta(days=7)
        
        latest_revenue = self.revenue_data[self.revenue_data['date'] == latest_date]['actual_revenue'].sum()
        previous_revenue = self.revenue_data[self.revenue_data['date'] == previous_date]['actual_revenue'].sum()
        
        if previous_revenue > 0:
            revenue_change = (latest_revenue - previous_revenue) / previous_revenue
            if revenue_change < -0.2:
                alerts.append({
                    'alert_type': '营收预警',
                    'alert_level': '高' if revenue_change < -0.3 else '中',
                    'store_name': '全部门店',
                    'alert_content': f'营收较上周同期下降{abs(revenue_change)*100:.1f}%',
                    'alert_time': latest_date.strftime('%Y-%m-%d %H:%M:%S'),
                    'is_handled': False,
                    'handler': None,
                    'response_hours': None
                })
        
        latest_inventory = self.inventory_data[self.inventory_data['date'] == latest_date]
        urgent_items = latest_inventory[latest_inventory['alert_status'] == '紧急']
        warning_items = latest_inventory[latest_inventory['alert_status'] == '预警']
        
        for _, item in urgent_items.iterrows():
            alerts.append({
                'alert_type': '库存预警',
                'alert_level': '高',
                'store_name': item['store_name'],
                'alert_content': f"{item['item_name']}库存紧急，当前库存:{item['current_stock']}，安全库存:{item['safety_stock']}",
                'alert_time': latest_date.strftime('%Y-%m-%d %H:%M:%S'),
                'is_handled': False,
                'handler': None,
                'response_hours': None
            })
        
        for _, item in warning_items.iterrows():
            alerts.append({
                'alert_type': '库存预警',
                'alert_level': '中',
                'store_name': item['store_name'],
                'alert_content': f"{item['item_name']}库存预警，当前库存:{item['current_stock']}，安全库存:{item['safety_stock']}",
                'alert_time': latest_date.strftime('%Y-%m-%d %H:%M:%S'),
                'is_handled': False,
                'handler': None,
                'response_hours': None
            })
        
        churn_members = len(self.member_data[self.member_data['activity_level'] == '流失'])
        total_members = len(self.member_data)
        churn_rate = churn_members / total_members if total_members > 0 else 0
        
        if churn_rate > 0.2:
            alerts.append({
                'alert_type': '会员预警',
                'alert_level': '高' if churn_rate > 0.3 else '中',
                'store_name': '全部门店',
                'alert_content': f'会员流失率较高，当前流失率:{churn_rate*100:.1f}%',
                'alert_time': latest_date.strftime('%Y-%m-%d %H:%M:%S'),
                'is_handled': False,
                'handler': None,
                'response_hours': None
            })
        
        latest_cost = self.cost_data[self.cost_data['date'] == latest_date]
        avg_cost_ratio = latest_cost['cost_ratio'].mean()
        
        if avg_cost_ratio > 0.75:
            alerts.append({
                'alert_type': '成本预警',
                'alert_level': '高' if avg_cost_ratio > 0.85 else '中',
                'store_name': '全部门店',
                'alert_content': f'成本率过高，当前成本率:{avg_cost_ratio*100:.1f}%',
                'alert_time': latest_date.strftime('%Y-%m-%d %H:%M:%S'),
                'is_handled': False,
                'handler': None,
                'response_hours': None
            })
        
        return pd.DataFrame(alerts)
    
    def calculate_kpi(self) -> dict:
        real_time_alerts = self.generate_real_time_alerts()
        all_alerts = pd.concat([self.alert_data, real_time_alerts], ignore_index=True)
        
        total_alerts = len(all_alerts)
        high_level_alerts = len(all_alerts[all_alerts['alert_level'] == '高'])
        medium_level_alerts = len(all_alerts[all_alerts['alert_level'] == '中'])
        low_level_alerts = len(all_alerts[all_alerts['alert_level'] == '低'])
        
        unhandled_alerts = len(all_alerts[all_alerts['is_handled'] == False])
        handled_alerts = len(all_alerts[all_alerts['is_handled'] == True])
        
        avg_response_time = all_alerts[all_alerts['response_hours'].notna()]['response_hours'].mean()
        
        return {
            'total_alerts': total_alerts,
            'high_level_alerts': high_level_alerts,
            'medium_level_alerts': medium_level_alerts,
            'low_level_alerts': low_level_alerts,
            'unhandled_alerts': unhandled_alerts,
            'handled_alerts': handled_alerts,
            'avg_response_time': avg_response_time
        }
    
    def render_kpi_metrics(self) -> tuple:
        kpis = self.calculate_kpi()
        
        fig_total = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_alerts'],
            number={'valueformat': ',', 'font': {'size': 36}},
            title={'text': "预警总数"}
        ))
        
        fig_high = go.Figure(go.Indicator(
            mode="number",
            value=kpis['high_level_alerts'],
            number={'valueformat': ',', 'font': {'size': 36, 'color': '#E74C3C'}},
            title={'text': "高优先级预警"}
        ))
        
        fig_unhandled = go.Figure(go.Indicator(
            mode="number",
            value=kpis['unhandled_alerts'],
            number={'valueformat': ',', 'font': {'size': 36, 'color': '#F39C12'}},
            title={'text': "待处理预警"}
        ))
        
        fig_response = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['avg_response_time'] if pd.notna(kpis['avg_response_time']) else 0,
            number={'suffix': '小时', 'valueformat': '.1f', 'font': {'size': 28}},
            gauge={
                'axis': {'range': [0, 72]},
                'bar': {'color': '#3498DB'},
                'steps': [
                    {'range': [0, 12], 'color': '#27AE60'},
                    {'range': [12, 24], 'color': '#F39C12'},
                    {'range': [24, 72], 'color': '#E74C3C'}
                ]
            },
            title={'text': "平均响应时间"}
        ))
        
        return fig_total, fig_high, fig_unhandled, fig_response
    
    def alert_type_distribution_chart(self) -> go.Figure:
        real_time_alerts = self.generate_real_time_alerts()
        all_alerts = pd.concat([self.alert_data, real_time_alerts], ignore_index=True)
        
        alert_type_data = all_alerts.groupby('alert_type').agg({
            'alert_type': 'count'
        }).rename(columns={'alert_type': 'count'}).reset_index()
        
        alert_type_data = alert_type_data.sort_values('count', ascending=False)
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "xy"}, {"type": "pie"}]],
            subplot_titles=('预警类型分布', '预警等级分布')
        )
        
        type_colors = {
            '库存预警': '#E74C3C',
            '营收预警': '#E67E22',
            '成本预警': '#F39C12',
            '客流预警': '#3498DB',
            '会员预警': '#9B59B6',
            '外卖预警': '#1ABC9C',
            '员工预警': '#95A5A6',
            '设备预警': '#34495E'
        }
        
        colors_1 = [type_colors.get(t, '#95A5A6') for t in alert_type_data['alert_type']]
        
        fig.add_trace(
            go.Bar(
                x=alert_type_data['alert_type'],
                y=alert_type_data['count'],
                text=[f'{v:,.0f}次' for v in alert_type_data['count']],
                textposition='auto',
                marker_color=colors_1,
                name='预警次数'
            ),
            row=1, col=1
        )
        
        level_data = all_alerts.groupby('alert_level').agg({
            'alert_level': 'count'
        }).rename(columns={'alert_level': 'count'}).reset_index()
        
        level_order = ['高', '中', '低']
        level_data['alert_level'] = pd.Categorical(level_data['alert_level'], categories=level_order, ordered=True)
        level_data = level_data.sort_values('alert_level')
        
        level_colors = {'高': '#E74C3C', '中': '#F39C12', '低': '#27AE60'}
        colors_2 = [level_colors.get(l, '#95A5A6') for l in level_data['alert_level']]
        
        fig.add_trace(
            go.Pie(
                labels=level_data['alert_level'],
                values=level_data['count'],
                marker_colors=colors_2,
                textinfo='label+percent+value',
                textfont={'size': 12},
                hole=0.4
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def store_alert_comparison_chart(self) -> go.Figure:
        real_time_alerts = self.generate_real_time_alerts()
        all_alerts = pd.concat([self.alert_data, real_time_alerts], ignore_index=True)
        
        store_alert_data = all_alerts.groupby('store_name').agg({
            'store_name': 'count',
            'is_handled': lambda x: (~x).sum()
        }).rename(columns={'store_name': 'total_alerts', 'is_handled': 'unhandled_alerts'}).reset_index()
        
        store_alert_data = store_alert_data.sort_values('total_alerts', ascending=False)
        
        fig = go.Figure()
        
        fig.add_trace(
            go.Bar(
                x=store_alert_data['store_name'],
                y=store_alert_data['total_alerts'],
                name='总预警数',
                marker_color='#3498DB'
            )
        )
        
        fig.add_trace(
            go.Bar(
                x=store_alert_data['store_name'],
                y=store_alert_data['unhandled_alerts'],
                name='待处理预警',
                marker_color='#E74C3C'
            )
        )
        
        fig.update_layout(
            barmode='group',
            title={
                'text': '各门店预警数量对比',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='门店',
            yaxis_title='预警数',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def render(self):
        st.markdown("""
        <div style='background: linear-gradient(90deg, #1a1a2e 0%, #16213e 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
            <h1 style='color: #00d4ff; text-align: center; font-size: 2.5em; margin: 0;'>🚨 经营预警大屏</h1>
            <p style='color: #a0a0a0; text-align: center; margin: 10px 0 0 0;'>实时监控经营风险与异常</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        fig_total, fig_high, fig_unhandled, fig_response = self.render_kpi_metrics()
        
        with col1:
            st.plotly_chart(fig_total, use_container_width=True)
        
        with col2:
            st.plotly_chart(fig_high, use_container_width=True)
        
        with col3:
            st.plotly_chart(fig_unhandled, use_container_width=True)
        
        with col4:
            st.plotly_chart(fig_response, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.alert_type_distribution_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.store_alert_comparison_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.subheader('⚠️ 实时预警列表')
        
        real_time_alerts = self.generate_real_time_alerts()
        
        if len(real_time_alerts) > 0:
            def color_alert_level(val):
                if val == '高':
                    return 'background-color: #E74C3C; color: white'
                elif val == '中':
                    return 'background-color: #F39C12; color: white'
                elif val == '低':
                    return 'background-color: #27AE60; color: white'
                else:
                    return ''
            
            styled_alerts = real_time_alerts.style.applymap(
                color_alert_level,
                subset=['alert_level']
            )
            
            st.dataframe(
                styled_alerts,
                use_container_width=True,
                column_config={
                    'alert_type': st.column_config.Column('预警类型', width='medium'),
                    'alert_level': st.column_config.Column('预警等级', width='small'),
                    'store_name': st.column_config.Column('门店', width='medium'),
                    'alert_content': st.column_config.Column('预警内容', width='large'),
                    'alert_time': st.column_config.Column('预警时间', width='medium'),
                    'is_handled': st.column_config.Column('是否处理', width='small')
                }
            )
        else:
            st.success('当前无实时预警！')
        
        st.markdown("---")
        
        st.subheader('📋 历史预警记录')
        with st.expander("查看历史预警数据"):
            display_cols = [
                'alert_type', 'alert_level', 'store_name', 'alert_content',
                'alert_time', 'is_handled', 'handler', 'response_hours'
            ]
            st.dataframe(
                self.alert_data[display_cols].sort_values('alert_time', ascending=False).head(50),
                use_container_width=True
            )
