import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

class CustomerFlowAnalysis:
    def __init__(self, data: pd.DataFrame, stores: pd.DataFrame):
        self.flow_data = data.copy()
        self.stores = stores.copy()
        self.flow_data['date'] = pd.to_datetime(self.flow_data['date'])
        
    def calculate_kpi(self) -> dict:
        latest_date = self.flow_data['date'].max()
        latest_data = self.flow_data[self.flow_data['date'] == latest_date]
        
        foot_traffic = latest_data['foot_traffic'].sum()
        customer_count = latest_data['customer_count'].sum()
        conversion_rate = customer_count / foot_traffic if foot_traffic > 0 else 0
        table_turnover = latest_data['table_turnover_rate'].mean()
        
        previous_date = latest_date - pd.Timedelta(days=1)
        previous_data = self.flow_data[self.flow_data['date'] == previous_date]
        
        prev_foot = previous_data['foot_traffic'].sum() if len(previous_data) > 0 else foot_traffic
        prev_customer = previous_data['customer_count'].sum() if len(previous_data) > 0 else customer_count
        
        foot_growth = (foot_traffic - prev_foot) / prev_foot if prev_foot > 0 else 0
        customer_growth = (customer_count - prev_customer) / prev_customer if prev_customer > 0 else 0
        
        return {
            'foot_traffic': foot_traffic,
            'customer_count': customer_count,
            'conversion_rate': conversion_rate,
            'table_turnover': table_turnover,
            'foot_growth': foot_growth,
            'customer_growth': customer_growth,
            'latest_date': latest_date.strftime('%Y-%m-%d')
        }
    
    def render_kpi_metrics(self) -> tuple:
        kpis = self.calculate_kpi()
        
        fig_foot = go.Figure(go.Indicator(
            mode="number+delta",
            value=kpis['foot_traffic'],
            number={'valueformat': ',', 'font': {'size': 36}},
            delta={'reference': kpis['foot_traffic'] / (1 + kpis['foot_growth']) if kpis['foot_growth'] != 1 else kpis['foot_traffic'],
                   'relative': True,
                   'increasing': {'color': '#2ECC71'},
                   'decreasing': {'color': '#E74C3C'}},
            title={'text': f"今日进店客流<br><span style='font-size:0.8em;color:gray'>{kpis['latest_date']}</span>"}
        ))
        
        fig_customer = go.Figure(go.Indicator(
            mode="number+delta",
            value=kpis['customer_count'],
            number={'valueformat': ',', 'font': {'size': 36}},
            delta={'reference': kpis['customer_count'] / (1 + kpis['customer_growth']) if kpis['customer_growth'] != 1 else kpis['customer_count'],
                   'relative': True,
                   'increasing': {'color': '#2ECC71'},
                   'decreasing': {'color': '#E74C3C'}},
            title={'text': "今日消费客流"}
        ))
        
        fig_conversion = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['conversion_rate'] * 100,
            number={'suffix': '%', 'valueformat': '.1f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': '#3498DB'},
                'steps': [
                    {'range': [0, 50], 'color': '#F39C12'},
                    {'range': [50, 70], 'color': '#2ECC71'},
                    {'range': [70, 100], 'color': '#27AE60'}
                ],
                'threshold': {
                    'line': {'color': 'red', 'width': 4},
                    'thickness': 0.75,
                    'value': 65
                }
            },
            title={'text': "转化率"}
        ))
        
        fig_turnover = go.Figure(go.Indicator(
            mode="number",
            value=kpis['table_turnover'],
            number={'valueformat': '.2f', 'font': {'size': 36}},
            title={'text': "翻台率"}
        ))
        
        return fig_foot, fig_customer, fig_conversion, fig_turnover
    
    def foot_traffic_trend_chart(self) -> go.Figure:
        daily_traffic = self.flow_data.groupby('date').agg({
            'foot_traffic': 'sum',
            'customer_count': 'sum',
            'conversion_rate': 'mean'
        }).reset_index()
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(
                x=daily_traffic['date'],
                y=daily_traffic['foot_traffic'],
                mode='lines+markers',
                name='进店客流',
                line=dict(color='#3498DB', width=3),
                marker=dict(size=6)
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                x=daily_traffic['date'],
                y=daily_traffic['customer_count'],
                mode='lines+markers',
                name='消费客流',
                line=dict(color='#2ECC71', width=3, dash='dot'),
                marker=dict(size=6)
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Bar(
                x=daily_traffic['date'],
                y=daily_traffic['conversion_rate'] * 100,
                name='转化率(%)',
                opacity=0.4,
                marker_color='#E67E22'
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title={
                'text': '客流趋势分析',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 20}
            },
            xaxis_title='日期',
            yaxis_title='客流人数',
            yaxis2_title='转化率 (%)',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def store_traffic_comparison_chart(self) -> go.Figure:
        store_traffic = self.flow_data.groupby(['store_name', 'weekday']).agg({
            'foot_traffic': 'mean',
            'customer_count': 'mean',
            'conversion_rate': 'mean',
            'table_turnover_rate': 'mean'
        }).reset_index()
        
        weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        weekday_names_cn = {'Monday': '周一', 'Tuesday': '周二', 'Wednesday': '周三',
                          'Thursday': '周四', 'Friday': '周五', 'Saturday': '周六', 'Sunday': '周日'}
        
        store_traffic['weekday'] = pd.Categorical(store_traffic['weekday'], categories=weekday_order, ordered=True)
        store_traffic = store_traffic.sort_values('weekday')
        store_traffic['weekday_cn'] = store_traffic['weekday'].map(weekday_names_cn)
        
        fig = px.line(
            store_traffic,
            x='weekday_cn',
            y='foot_traffic',
            color='store_name',
            markers=True,
            labels={
                'foot_traffic': '平均进店客流',
                'weekday_cn': '星期'
            }
        )
        
        fig.update_layout(
            title={
                'text': '各门店周客流分布',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def age_distribution_chart(self) -> go.Figure:
        age_data = self.flow_data.agg({
            'age_group_18_25': 'sum',
            'age_group_26_35': 'sum',
            'age_group_36_45': 'sum',
            'age_group_46_55': 'sum',
            'age_group_55_plus': 'sum'
        }).reset_index()
        
        age_data.columns = ['age_group', 'count']
        age_data['age_group_cn'] = ['18-25岁', '26-35岁', '36-45岁', '46-55岁', '55岁以上']
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "bar"}, {"type": "pie"}]],
            subplot_titles=('年龄分布柱状图', '年龄分布占比')
        )
        
        colors = px.colors.qualitative.Pastel
        
        fig.add_trace(
            go.Bar(
                x=age_data['age_group_cn'],
                y=age_data['count'],
                text=[f'{v:,.0f}人' for v in age_data['count']],
                textposition='auto',
                marker_color=colors[:len(age_data)],
                name='人数'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Pie(
                labels=age_data['age_group_cn'],
                values=age_data['count'],
                marker_colors=colors[:len(age_data)],
                textinfo='label+percent',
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
    
    def gender_distribution_chart(self) -> go.Figure:
        gender_data = self.flow_data.agg({
            'male_count': 'sum',
            'female_count': 'sum'
        }).reset_index()
        
        gender_data.columns = ['gender', 'count']
        gender_data['gender_cn'] = ['男性', '女性']
        
        fig = px.treemap(
            gender_data,
            path=['gender_cn'],
            values='count',
            color='gender_cn',
            color_discrete_map={'男性': '#3498DB', '女性': '#E91E63'}
        )
        
        fig.update_layout(
            title={
                'text': '性别分布',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def hourly_traffic_chart(self) -> go.Figure:
        hourly_cols = [f'hourly_traffic_{hour:02d}' for hour in range(6, 24)]
        
        hourly_traffic = self.flow_data[hourly_cols].sum()
        
        def format_hour(col_name):
            parts = col_name.split('_')
            hour_num = int(parts[2])
            return f'{hour_num:02d}:00'
        
        hourly_traffic.index = [format_hour(hour) for hour in hourly_cols]
        hourly_traffic = hourly_traffic.reset_index()
        hourly_traffic.columns = ['hour', 'traffic']
        
        fig = go.Figure()
        
        fig.add_trace(
            go.Scatter(
                x=hourly_traffic['hour'],
                y=hourly_traffic['traffic'],
                mode='lines+markers+text',
                line=dict(color='#E74C3C', width=3),
                marker=dict(size=10, color='#E74C3C'),
                text=[f'{int(v)}' for v in hourly_traffic['traffic']],
                textposition='top center'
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
        
        fig.add_annotation(
            x='12:00',
            y=max(hourly_traffic['traffic']) * 0.9,
            text="午市高峰",
            showarrow=False,
            font=dict(size=12, color='#E67E22')
        )
        
        fig.add_annotation(
            x='18:30',
            y=max(hourly_traffic['traffic']) * 0.9,
            text="晚市高峰",
            showarrow=False,
            font=dict(size=12, color='#E67E22')
        )
        
        fig.update_layout(
            title={
                'text': '时段客流分布',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='时段',
            yaxis_title='客流人数',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def queue_and_wait_chart(self) -> go.Figure:
        queue_data = self.flow_data.groupby('date').agg({
            'queue_count': 'mean',
            'avg_wait_time_minutes': 'mean'
        }).reset_index()
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Bar(
                x=queue_data['date'],
                y=queue_data['queue_count'],
                name='平均排队人数',
                marker_color='#9B59B6',
                opacity=0.7
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                x=queue_data['date'],
                y=queue_data['avg_wait_time_minutes'],
                mode='lines+markers',
                name='平均等待时间(分钟)',
                line=dict(color='#E67E22', width=2),
                marker=dict(size=6)
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title={
                'text': '排队情况分析',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='日期',
            yaxis_title='排队人数',
            yaxis2_title='等待时间(分钟)',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def stay_time_analysis_chart(self) -> go.Figure:
        stay_data = self.flow_data.groupby('date').agg({
            'avg_stay_time_minutes': 'mean',
            'table_turnover_rate': 'mean'
        }).reset_index()
        
        fig = make_subplots(rows=1, cols=2)
        
        fig.add_trace(
            go.Histogram(
                x=self.flow_data['avg_stay_time_minutes'],
                nbinsx=15,
                marker_color='#3498DB',
                opacity=0.7,
                name='平均停留时间分布'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=stay_data['date'],
                y=stay_data['avg_stay_time_minutes'],
                mode='lines+markers',
                name='平均停留时间',
                line=dict(color='#3498DB', width=2)
            ),
            row=1, col=2
        )
        
        fig.add_trace(
            go.Scatter(
                x=stay_data['date'],
                y=stay_data['table_turnover_rate'],
                mode='lines+markers',
                name='翻台率',
                line=dict(color='#E67E22', width=2, dash='dot')
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            title={
                'text': '顾客停留时间与翻台率分析',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='停留时间(分钟)',
            yaxis_title='频次',
            height=400,
            template='plotly_white',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        return fig
    
    def render(self):
        st.markdown("""
        <div style='background: linear-gradient(90deg, #1a1a2e 0%, #16213e 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
            <h1 style='color: #00d4ff; text-align: center; font-size: 2.5em; margin: 0;'>👥 客流分析大屏</h1>
            <p style='color: #a0a0a0; text-align: center; margin: 10px 0 0 0;'>实时监控门店客流数据</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        fig_foot, fig_customer, fig_conversion, fig_turnover = self.render_kpi_metrics()
        
        with col1:
            st.plotly_chart(fig_foot, use_container_width=True)
        
        with col2:
            st.plotly_chart(fig_customer, use_container_width=True)
        
        with col3:
            st.plotly_chart(fig_conversion, use_container_width=True)
        
        with col4:
            st.plotly_chart(fig_turnover, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.foot_traffic_trend_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.store_traffic_comparison_chart(), use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.age_distribution_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.gender_distribution_chart(), use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.hourly_traffic_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.queue_and_wait_chart(), use_container_width=True)
        
        st.plotly_chart(self.stay_time_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.subheader('📋 客流数据明细')
        with st.expander("查看详细数据"):
            display_cols = [
                'date', 'store_name', 'foot_traffic', 'customer_count',
                'conversion_rate', 'avg_stay_time_minutes', 'table_turnover_rate',
                'queue_count', 'avg_wait_time_minutes'
            ]
            st.dataframe(
                self.flow_data[display_cols].sort_values('date', ascending=False).head(50),
                use_container_width=True
            )
