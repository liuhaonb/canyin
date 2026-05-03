import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

class TakeoutAnalysis:
    def __init__(self, data: pd.DataFrame, stores: pd.DataFrame):
        self.takeout_data = data.copy()
        self.stores = stores.copy()
        self.takeout_data['order_date'] = pd.to_datetime(self.takeout_data['order_date'])
        
    def calculate_kpi(self) -> dict:
        latest_date = self.takeout_data['order_date'].max()
        latest_data = self.takeout_data[self.takeout_data['order_date'] == latest_date]
        
        total_orders = len(latest_data)
        total_revenue = latest_data['order_amount'].sum()
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        
        good_reviews = latest_data['is_good_review'].sum()
        total_reviews = len(latest_data[latest_data['is_good_review'] | latest_data['is_bad_review']])
        good_rate = good_reviews / total_reviews if total_reviews > 0 else 0
        
        avg_delivery_time = latest_data['delivery_duration_minutes'].mean()
        
        refund_rate = len(latest_data[latest_data['is_refunded'] == True]) / total_orders if total_orders > 0 else 0
        
        return {
            'total_orders': total_orders,
            'total_revenue': total_revenue,
            'avg_order_value': avg_order_value,
            'good_rate': good_rate,
            'avg_delivery_time': avg_delivery_time,
            'refund_rate': refund_rate,
            'latest_date': latest_date.strftime('%Y-%m-%d')
        }
    
    def render_kpi_metrics(self) -> tuple:
        kpis = self.calculate_kpi()
        
        fig_orders = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_orders'],
            number={'valueformat': ',', 'font': {'size': 36}},
            title={'text': f"今日外卖订单<br><span style='font-size:0.8em;color:gray'>{kpis['latest_date']}</span>"}
        ))
        
        fig_revenue = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_revenue'],
            number={'prefix': '¥', 'valueformat': ',', 'font': {'size': 36}},
            title={'text': "今日外卖营收"}
        ))
        
        fig_good_rate = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['good_rate'] * 100,
            number={'suffix': '%', 'valueformat': '.1f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': '#E67E22'},
                'steps': [
                    {'range': [0, 60], 'color': '#E74C3C'},
                    {'range': [60, 85], 'color': '#F39C12'},
                    {'range': [85, 100], 'color': '#27AE60'}
                ]
            },
            title={'text': "好评率"}
        ))
        
        fig_delivery = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['avg_delivery_time'],
            number={'suffix': '分钟', 'valueformat': '.1f', 'font': {'size': 30}},
            gauge={
                'axis': {'range': [0, 90]},
                'bar': {'color': '#3498DB'},
                'steps': [
                    {'range': [0, 30], 'color': '#27AE60'},
                    {'range': [30, 50], 'color': '#F39C12'},
                    {'range': [50, 90], 'color': '#E74C3C'}
                ]
            },
            title={'text': "平均配送时长"}
        ))
        
        return fig_orders, fig_revenue, fig_good_rate, fig_delivery
    
    def platform_analysis_chart(self) -> go.Figure:
        platform_data = self.takeout_data.groupby('platform').agg({
            'order_id': 'count',
            'order_amount': 'sum',
            'actual_payment': 'sum',
            'platform_fee': 'sum',
            'is_good_review': 'mean',
            'is_bad_review': 'mean',
            'delivery_duration_minutes': 'mean',
            'is_refunded': 'mean'
        }).reset_index()
        
        platform_data.columns = [
            'platform', 'order_count', 'total_revenue', 'actual_payment',
            'platform_fee', 'good_rate', 'bad_rate', 'avg_delivery_time', 'refund_rate'
        ]
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "bar"}, {"type": "pie"}]],
            subplot_titles=('各平台订单对比', '各平台营收占比')
        )
        
        platform_colors = {
            '美团': '#E67E22',
            '饿了么': '#1ABC9C',
            '自配送': '#9B59B6'
        }
        
        colors = [platform_colors.get(p, '#95A5A6') for p in platform_data['platform']]
        
        fig.add_trace(
            go.Bar(
                x=platform_data['platform'],
                y=platform_data['order_count'],
                text=[f'{v:,.0f}单' for v in platform_data['order_count']],
                textposition='auto',
                marker_color=colors,
                name='订单数'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Pie(
                labels=platform_data['platform'],
                values=platform_data['total_revenue'],
                marker_colors=colors,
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
    
    def delivery_hourly_chart(self) -> go.Figure:
        hourly_data = self.takeout_data.groupby('order_hour').agg({
            'order_id': 'count',
            'order_amount': 'sum',
            'is_peak_hour': 'first'
        }).reset_index()
        
        hourly_data = hourly_data.sort_values('order_hour')
        
        fig = go.Figure()
        
        fig.add_trace(
            go.Bar(
                x=hourly_data['order_hour'].astype(str) + ':00',
                y=hourly_data['order_count'],
                text=[f'{v:,.0f}单' for v in hourly_data['order_count']],
                textposition='auto',
                marker_color=[
                    '#E74C3C' if is_peak else '#3498DB' 
                    for is_peak in hourly_data['is_peak_hour']
                ],
                name='订单数'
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
                'text': '外卖时段订单分布（红色为高峰时段）',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='时段',
            yaxis_title='订单数',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def review_analysis_chart(self) -> go.Figure:
        platform_reviews = self.takeout_data.groupby('platform').agg({
            'is_good_review': 'mean',
            'is_bad_review': 'mean',
            'review_score': 'mean'
        }).reset_index()
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('各平台好评率对比', '评分分布')
        )
        
        platform_colors = {
            '美团': '#E67E22',
            '饿了么': '#1ABC9C',
            '自配送': '#9B59B6'
        }
        
        colors = [platform_colors.get(p, '#95A5A6') for p in platform_reviews['platform']]
        
        fig.add_trace(
            go.Bar(
                x=platform_reviews['platform'],
                y=platform_reviews['is_good_review'] * 100,
                text=[f'{v:.1f}%' for v in platform_reviews['is_good_review'] * 100],
                textposition='auto',
                marker_color=colors,
                name='好评率'
            ),
            row=1, col=1
        )
        
        score_dist = self.takeout_data['review_score'].value_counts().reset_index()
        score_dist.columns = ['score', 'count']
        score_dist = score_dist.sort_values('score')
        
        fig.add_trace(
            go.Bar(
                x=score_dist['score'].astype(str) + '星',
                y=score_dist['count'],
                text=[f'{v:,.0f}' for v in score_dist['count']],
                textposition='auto',
                marker_color=px.colors.sequential.RdYlGn,
                name='评价数'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def refund_analysis_chart(self) -> go.Figure:
        refund_data = self.takeout_data.groupby('platform').agg({
            'is_refunded': 'sum',
            'order_id': 'count',
            'refund_amount': 'sum'
        }).reset_index()
        
        refund_data['refund_rate'] = refund_data['is_refunded'] / refund_data['order_id']
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('各平台退款率对比', '退款金额对比')
        )
        
        platform_colors = {
            '美团': '#E67E22',
            '饿了么': '#1ABC9C',
            '自配送': '#9B59B6'
        }
        
        colors = [platform_colors.get(p, '#95A5A6') for p in refund_data['platform']]
        
        fig.add_trace(
            go.Bar(
                x=refund_data['platform'],
                y=refund_data['refund_rate'] * 100,
                text=[f'{v:.2f}%' for v in refund_data['refund_rate'] * 100],
                textposition='auto',
                marker_color=['#E74C3C' if v > 0.05 else '#F39C12' if v > 0.02 else '#27AE60' for v in refund_data['refund_rate']],
                name='退款率'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=refund_data['platform'],
                y=refund_data['refund_amount'],
                text=[f'¥{v:,.0f}' for v in refund_data['refund_amount']],
                textposition='auto',
                marker_color=colors,
                name='退款金额'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def distance_analysis_chart(self) -> go.Figure:
        self.takeout_data['distance_category'] = pd.cut(
            self.takeout_data['distance_km'],
            bins=[0, 1, 2, 3, 5, 10],
            labels=['1km内', '1-2km', '2-3km', '3-5km', '5km+']
        )
        
        distance_data = self.takeout_data.groupby('distance_category').agg({
            'order_id': 'count',
            'order_amount': 'sum',
            'delivery_duration_minutes': 'mean',
            'is_good_review': 'mean'
        }).reset_index()
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('配送距离订单分布', '配送距离vs配送时间')
        )
        
        fig.add_trace(
            go.Pie(
                labels=distance_data['distance_category'],
                values=distance_data['order_id'],
                marker_colors=px.colors.qualitative.Set3,
                textinfo='label+percent',
                textfont={'size': 12},
                hole=0.4
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=distance_data['distance_category'],
                y=distance_data['delivery_duration_minutes'],
                mode='lines+markers+text',
                text=[f'{v:.1f}分钟' for v in distance_data['delivery_duration_minutes']],
                textposition='top center',
                line=dict(color='#3498DB', width=3),
                marker=dict(size=10, color='#3498DB'),
                name='平均配送时间'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def platform_fee_analysis_chart(self) -> go.Figure:
        platform_fee_data = self.takeout_data.groupby('platform').agg({
            'order_amount': 'sum',
            'platform_fee': 'sum',
            'actual_payment': 'sum'
        }).reset_index()
        
        platform_fee_data['fee_ratio'] = platform_fee_data['platform_fee'] / platform_fee_data['order_amount']
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('平台佣金对比', '佣金率对比')
        )
        
        platform_colors = {
            '美团': '#E67E22',
            '饿了么': '#1ABC9C',
            '自配送': '#9B59B6'
        }
        
        colors = [platform_colors.get(p, '#95A5A6') for p in platform_fee_data['platform']]
        
        fig.add_trace(
            go.Bar(
                x=platform_fee_data['platform'],
                y=platform_fee_data['platform_fee'],
                text=[f'¥{v:,.0f}' for v in platform_fee_data['platform_fee']],
                textposition='auto',
                marker_color=colors,
                name='平台佣金'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=platform_fee_data['platform'],
                y=platform_fee_data['fee_ratio'] * 100,
                text=[f'{v:.1f}%' for v in platform_fee_data['fee_ratio'] * 100],
                textposition='auto',
                marker_color=colors,
                name='佣金率'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def render(self):
        st.markdown("""
        <div style='background: linear-gradient(90deg, #1a1a2e 0%, #16213e 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
            <h1 style='color: #00d4ff; text-align: center; font-size: 2.5em; margin: 0;'>🚗 外卖分析大屏</h1>
            <p style='color: #a0a0a0; text-align: center; margin: 10px 0 0 0;'>分析外卖订单与配送效率</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        fig_orders, fig_revenue, fig_good_rate, fig_delivery = self.render_kpi_metrics()
        
        with col1:
            st.plotly_chart(fig_orders, use_container_width=True)
        
        with col2:
            st.plotly_chart(fig_revenue, use_container_width=True)
        
        with col3:
            st.plotly_chart(fig_good_rate, use_container_width=True)
        
        with col4:
            st.plotly_chart(fig_delivery, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.platform_analysis_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.delivery_hourly_chart(), use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.review_analysis_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.refund_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.distance_analysis_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.platform_fee_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.subheader('📋 外卖订单明细')
        with st.expander("查看详细数据"):
            display_cols = [
                'order_id', 'order_date', 'order_hour', 'store_name', 'platform',
                'order_amount', 'delivery_fee', 'platform_fee', 'actual_payment',
                'delivery_duration_minutes', 'review_score', 'is_refunded', 'distance_km'
            ]
            st.dataframe(
                self.takeout_data[display_cols].sort_values('order_date', ascending=False).head(50),
                use_container_width=True
            )
