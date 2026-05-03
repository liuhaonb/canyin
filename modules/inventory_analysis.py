import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

class InventoryAnalysis:
    def __init__(self, data: pd.DataFrame, stores: pd.DataFrame):
        self.inventory_data = data.copy()
        self.stores = stores.copy()
        self.inventory_data['date'] = pd.to_datetime(self.inventory_data['date'])
        
    def calculate_kpi(self) -> dict:
        latest_date = self.inventory_data['date'].max()
        latest_data = self.inventory_data[self.inventory_data['date'] == latest_date]
        
        total_stock_value = latest_data['stock_value'].sum()
        total_items = len(latest_data)
        
        alert_items = len(latest_data[latest_data['alert_status'] != '正常'])
        urgent_items = len(latest_data[latest_data['alert_status'] == '紧急'])
        
        avg_turnover = latest_data['turnover_rate'].mean()
        
        return {
            'total_stock_value': total_stock_value,
            'total_items': total_items,
            'alert_items': alert_items,
            'urgent_items': urgent_items,
            'avg_turnover': avg_turnover,
            'latest_date': latest_date.strftime('%Y-%m-%d')
        }
    
    def render_kpi_metrics(self) -> tuple:
        kpis = self.calculate_kpi()
        
        fig_value = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_stock_value'],
            number={'prefix': '¥', 'valueformat': ',', 'font': {'size': 36}},
            title={'text': f"库存总价值<br><span style='font-size:0.8em;color:gray'>{kpis['latest_date']}</span>"}
        ))
        
        fig_items = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_items'],
            number={'valueformat': ',', 'font': {'size': 36}},
            title={'text': "库存品项数"}
        ))
        
        fig_alerts = go.Figure(go.Indicator(
            mode="number+delta",
            value=kpis['alert_items'],
            number={'valueformat': ',', 'font': {'size': 36, 'color': '#E74C3C'}},
            delta={'reference': 0, 'relative': False, 'increasing': {'color': '#E74C3C'}},
            title={'text': "预警品项数"}
        ))
        
        fig_turnover = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['avg_turnover'],
            number={'valueformat': '.2f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 10]},
                'bar': {'color': '#3498DB'},
                'steps': [
                    {'range': [0, 3], 'color': '#E74C3C'},
                    {'range': [3, 6], 'color': '#F39C12'},
                    {'range': [6, 10], 'color': '#27AE60'}
                ]
            },
            title={'text': "平均库存周转率"}
        ))
        
        return fig_value, fig_items, fig_alerts, fig_turnover
    
    def category_stock_chart(self) -> go.Figure:
        latest_date = self.inventory_data['date'].max()
        latest_data = self.inventory_data[self.inventory_data['date'] == latest_date]
        
        category_data = latest_data.groupby('category').agg({
            'current_stock': 'sum',
            'stock_value': 'sum',
            'safety_stock': 'sum'
        }).reset_index()
        
        category_data = category_data.sort_values('stock_value', ascending=False)
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('各品类库存价值', '各品类库存数量')
        )
        
        colors = px.colors.qualitative.Set3
        
        fig.add_trace(
            go.Bar(
                x=category_data['category'],
                y=category_data['stock_value'],
                text=[f'¥{v:,.0f}' for v in category_data['stock_value']],
                textposition='auto',
                marker_color=colors[:len(category_data)],
                name='库存价值'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=category_data['category'],
                y=category_data['current_stock'],
                text=[f'{v:,.0f}' for v in category_data['current_stock']],
                textposition='auto',
                marker_color=colors[len(category_data):],
                name='库存数量'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def stock_alert_chart(self) -> go.Figure:
        latest_date = self.inventory_data['date'].max()
        latest_data = self.inventory_data[self.inventory_data['date'] == latest_date]
        
        alert_data = latest_data.groupby(['category', 'alert_status']).agg({
            'item_id': 'count'
        }).reset_index()
        
        alert_pivot = alert_data.pivot(index='category', columns='alert_status', values='item_id').fillna(0)
        
        for status in ['正常', '预警', '紧急']:
            if status not in alert_pivot.columns:
                alert_pivot[status] = 0
        
        alert_pivot = alert_pivot.reset_index()
        
        fig = go.Figure()
        
        alert_colors = {
            '正常': '#27AE60',
            '预警': '#F39C12',
            '紧急': '#E74C3C'
        }
        
        for status, color in alert_colors.items():
            fig.add_trace(
                go.Bar(
                    name=status,
                    x=alert_pivot['category'],
                    y=alert_pivot[status],
                    marker_color=color,
                    text=[f'{int(v)}' for v in alert_pivot[status]],
                    textposition='auto'
                )
            )
        
        fig.update_layout(
            barmode='stack',
            title={
                'text': '各品类库存预警状态分布',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='品类',
            yaxis_title='品项数',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def stock_trend_chart(self) -> go.Figure:
        daily_stock = self.inventory_data.groupby('date').agg({
            'stock_value': 'sum',
            'current_stock': 'sum',
            'stock_in': 'sum',
            'stock_out': 'sum'
        }).reset_index()
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(
                x=daily_stock['date'],
                y=daily_stock['stock_value'],
                mode='lines',
                name='库存价值',
                line=dict(color='#3498DB', width=3)
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Bar(
                x=daily_stock['date'],
                y=daily_stock['stock_in'],
                name='入库量',
                opacity=0.6,
                marker_color='#27AE60'
            ),
            secondary_y=True
        )
        
        fig.add_trace(
            go.Bar(
                x=daily_stock['date'],
                y=daily_stock['stock_out'],
                name='出库量',
                opacity=0.4,
                marker_color='#E74C3C'
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title={
                'text': '库存价值与出入库趋势',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='日期',
            yaxis_title='库存价值 (¥)',
            yaxis2_title='出入库数量',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def urgent_items_table(self) -> pd.DataFrame:
        latest_date = self.inventory_data['date'].max()
        latest_data = self.inventory_data[self.inventory_data['date'] == latest_date]
        
        urgent_data = latest_data[latest_data['alert_status'].isin(['紧急', '预警'])].copy()
        
        urgent_data['stock_status'] = urgent_data.apply(
            lambda x: '正常' if x['current_stock'] >= x['safety_stock'] else 
                      '预警' if x['current_stock'] >= x['min_stock'] else '紧急',
            axis=1
        )
        
        display_cols = [
            'item_name', 'category', 'unit', 'current_stock', 'safety_stock',
            'min_stock', 'purchase_price', 'alert_status'
        ]
        
        return urgent_data[display_cols].sort_values('current_stock', ascending=True)
    
    def turnover_analysis_chart(self) -> go.Figure:
        latest_date = self.inventory_data['date'].max()
        latest_data = self.inventory_data[self.inventory_data['date'] == latest_date]
        
        fig = px.box(
            latest_data,
            x='category',
            y='turnover_rate',
            color='category',
            title='各品类库存周转率分布',
            labels={
                'turnover_rate': '周转率',
                'category': '品类'
            },
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        
        fig.update_layout(
            height=400,
            template='plotly_white',
            showlegend=False
        )
        
        return fig
    
    def loss_analysis_chart(self) -> go.Figure:
        loss_data = self.inventory_data.groupby('category').agg({
            'loss': 'sum',
            'stock_out': 'sum'
        }).reset_index()
        
        loss_data['loss_rate'] = loss_data['loss'] / (loss_data['loss'] + loss_data['stock_out'])
        loss_data = loss_data.sort_values('loss', ascending=False)
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('各品类损耗金额', '损耗率')
        )
        
        colors = px.colors.qualitative.Set3
        
        fig.add_trace(
            go.Bar(
                x=loss_data['category'],
                y=loss_data['loss'],
                text=[f'{v:,.0f}' for v in loss_data['loss']],
                textposition='auto',
                marker_color=colors[:len(loss_data)],
                name='损耗量'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=loss_data['category'],
                y=loss_data['loss_rate'] * 100,
                text=[f'{v:.2f}%' for v in loss_data['loss_rate'] * 100],
                textposition='auto',
                marker_color=['#E74C3C' if v > 0.05 else '#F39C12' if v > 0.02 else '#27AE60' for v in loss_data['loss_rate']],
                name='损耗率'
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
            <h1 style='color: #00d4ff; text-align: center; font-size: 2.5em; margin: 0;'>📦 库存分析大屏</h1>
            <p style='color: #a0a0a0; text-align: center; margin: 10px 0 0 0;'>实时监控库存状态与周转效率</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        fig_value, fig_items, fig_alerts, fig_turnover = self.render_kpi_metrics()
        
        with col1:
            st.plotly_chart(fig_value, use_container_width=True)
        
        with col2:
            st.plotly_chart(fig_items, use_container_width=True)
        
        with col3:
            st.plotly_chart(fig_alerts, use_container_width=True)
        
        with col4:
            st.plotly_chart(fig_turnover, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.category_stock_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.stock_alert_chart(), use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.stock_trend_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.turnover_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.plotly_chart(self.loss_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.subheader('⚠️ 库存预警明细")
        urgent_items = self.urgent_items_table()
        
        if len(urgent_items) > 0:
            st.dataframe(
                urgent_items,
                use_container_width=True,
                column_config={
                    'alert_status': st.column_config.SelectboxColumn(
                        '预警状态',
                        help='库存预警状态',
                        options=['正常', '预警', '紧急'],
                        width='small'
                    )
                }
            )
        else:
            st.success('当前无库存预警品项！')
        
        st.markdown("---")
        
        st.subheader('📋 库存数据明细")
        with st.expander("查看详细数据"):
            latest_date = self.inventory_data['date'].max()
            latest_data = self.inventory_data[self.inventory_data['date'] == latest_date]
            
            display_cols = [
                'item_name', 'category', 'unit', 'current_stock', 'safety_stock',
                'min_stock', 'purchase_price', 'selling_price', 'turnover_rate',
                'alert_status', 'stock_value'
            ]
            st.dataframe(
                latest_data[display_cols].sort_values('current_stock', ascending=True).head(50),
                use_container_width=True
            )
