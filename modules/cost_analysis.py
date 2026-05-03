import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

class CostAnalysis:
    def __init__(self, data: pd.DataFrame, stores: pd.DataFrame):
        self.cost_data = data.copy()
        self.stores = stores.copy()
        self.cost_data['date'] = pd.to_datetime(self.cost_data['date'])
        
    def calculate_kpi(self) -> dict:
        latest_date = self.cost_data['date'].max()
        latest_data = self.cost_data[self.cost_data['date'] == latest_date]
        
        total_cost = latest_data['total_cost'].sum()
        total_revenue = latest_data['total_revenue'].sum()
        avg_gross_margin = latest_data['gross_margin'].mean()
        avg_net_margin = latest_data['net_margin'].mean()
        
        previous_date = latest_date - pd.Timedelta(days=1)
        previous_data = self.cost_data[self.cost_data['date'] == previous_date]
        
        prev_cost = previous_data['total_cost'].sum() if len(previous_data) > 0 else total_cost
        cost_growth = (total_cost - prev_cost) / prev_cost if prev_cost > 0 else 0
        
        return {
            'total_cost': total_cost,
            'total_revenue': total_revenue,
            'avg_gross_margin': avg_gross_margin,
            'avg_net_margin': avg_net_margin,
            'cost_growth': cost_growth,
            'latest_date': latest_date.strftime('%Y-%m-%d')
        }
    
    def render_kpi_metrics(self) -> tuple:
        kpis = self.calculate_kpi()
        
        fig_cost = go.Figure(go.Indicator(
            mode="number+delta",
            value=kpis['total_cost'],
            number={'prefix': '¥', 'valueformat': ',', 'font': {'size': 36}},
            delta={'reference': kpis['total_cost'] / (1 + kpis['cost_growth']) if kpis['cost_growth'] != 1 else kpis['total_cost'],
                   'relative': True,
                   'increasing': {'color': '#E74C3C'},
                   'decreasing': {'color': '#2ECC71'}},
            title={'text': f"今日总成本<br><span style='font-size:0.8em;color:gray'>{kpis['latest_date']}</span>"}
        ))
        
        fig_revenue = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_revenue'],
            number={'prefix': '¥', 'valueformat': ',', 'font': {'size': 36}},
            title={'text': "今日营收"}
        ))
        
        fig_gross_margin = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['avg_gross_margin'] * 100,
            number={'suffix': '%', 'valueformat': '.1f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': '#3498DB'},
                'steps': [
                    {'range': [0, 40], 'color': '#E74C3C'},
                    {'range': [40, 60], 'color': '#F39C12'},
                    {'range': [60, 100], 'color': '#27AE60'}
                ]
            },
            title={'text': "毛利率"}
        ))
        
        fig_net_margin = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['avg_net_margin'] * 100,
            number={'suffix': '%', 'valueformat': '.1f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 50]},
                'bar': {'color': '#9B59B6'},
                'steps': [
                    {'range': [0, 10], 'color': '#E74C3C'},
                    {'range': [10, 20], 'color': '#F39C12'},
                    {'range': [20, 50], 'color': '#27AE60'}
                ]
            },
            title={'text': "净利率"}
        ))
        
        return fig_cost, fig_revenue, fig_gross_margin, fig_net_margin
    
    def cost_structure_chart(self) -> go.Figure:
        latest_date = self.cost_data['date'].max()
        latest_data = self.cost_data[self.cost_data['date'] == latest_date]
        
        cost_types = {
            '食材成本': latest_data['food_cost'].sum(),
            '人工成本': latest_data['labor_cost'].sum(),
            '租金成本': latest_data['rent_cost'].sum(),
            '水电成本': latest_data['utility_cost'].sum(),
            '营销成本': latest_data['marketing_cost'].sum(),
            '其他成本': latest_data['other_cost'].sum()
        }
        
        cost_df = pd.DataFrame({
            'cost_type': list(cost_types.keys()),
            'amount': list(cost_types.values())
        })
        
        cost_df = cost_df.sort_values('amount', ascending=False)
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "bar"}, {"type": "pie"}]],
            subplot_titles=('成本构成分析', '成本占比')
        )
        
        colors = ['#E74C3C', '#3498DB', '#9B59B6', '#F39C12', '#1ABC9C', '#95A5A6']
        
        fig.add_trace(
            go.Bar(
                x=cost_df['cost_type'],
                y=cost_df['amount'],
                text=[f'¥{v:,.0f}' for v in cost_df['amount']],
                textposition='auto',
                marker_color=colors,
                name='成本金额'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Pie(
                labels=cost_df['cost_type'],
                values=cost_df['amount'],
                marker_colors=colors,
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
    
    def labor_cost_detail_chart(self) -> go.Figure:
        latest_date = self.cost_data['date'].max()
        latest_data = self.cost_data[self.cost_data['date'] == latest_date]
        
        labor_details = {
            '基本工资': latest_data['base_salary_cost'].sum(),
            '绩效奖金': latest_data['bonus_cost'].sum(),
            '社保福利': latest_data['social_security_cost'].sum(),
            '其他人工': latest_data['other_labor_cost'].sum()
        }
        
        labor_df = pd.DataFrame({
            'item': list(labor_details.keys()),
            'amount': list(labor_details.values())
        })
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('人工成本构成', '水电成本构成')
        )
        
        labor_colors = ['#3498DB', '#27AE60', '#9B59B6', '#F39C12']
        
        fig.add_trace(
            go.Bar(
                x=labor_df['item'],
                y=labor_df['amount'],
                text=[f'¥{v:,.0f}' for v in labor_df['amount']],
                textposition='auto',
                marker_color=labor_colors,
                name='人工成本'
            ),
            row=1, col=1
        )
        
        utility_details = {
            '电费': latest_data['electricity_cost'].sum(),
            '水费': latest_data['water_cost'].sum(),
            '燃气费': latest_data['gas_cost'].sum(),
            '其他水电': latest_data['other_utility_cost'].sum()
        }
        
        utility_df = pd.DataFrame({
            'item': list(utility_details.keys()),
            'amount': list(utility_details.values())
        })
        
        utility_colors = ['#E74C3C', '#3498DB', '#F39C12', '#95A5A6']
        
        fig.add_trace(
            go.Bar(
                x=utility_df['item'],
                y=utility_df['amount'],
                text=[f'¥{v:,.0f}' for v in utility_df['amount']],
                textposition='auto',
                marker_color=utility_colors,
                name='水电成本'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def cost_trend_chart(self) -> go.Figure:
        daily_cost = self.cost_data.groupby('date').agg({
            'total_cost': 'sum',
            'total_revenue': 'sum',
            'gross_margin': 'mean',
            'net_margin': 'mean'
        }).reset_index()
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(
                x=daily_cost['date'],
                y=daily_cost['total_revenue'],
                mode='lines',
                name='营收',
                line=dict(color='#27AE60', width=3)
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                x=daily_cost['date'],
                y=daily_cost['total_cost'],
                mode='lines',
                name='成本',
                line=dict(color='#E74C3C', width=3)
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                x=daily_cost['date'],
                y=daily_cost['gross_margin'] * 100,
                mode='lines',
                name='毛利率(%)',
                line=dict(color='#3498DB', width=2, dash='dot')
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title={
                'text': '营收、成本与毛利趋势',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='日期',
            yaxis_title='金额 (¥)',
            yaxis2_title='毛利率 (%)',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def store_cost_comparison_chart(self) -> go.Figure:
        store_cost = self.cost_data.groupby('store_name').agg({
            'total_cost': 'sum',
            'total_revenue': 'sum',
            'cost_ratio': 'mean',
            'gross_margin': 'mean',
            'net_margin': 'mean'
        }).reset_index()
        
        store_cost = store_cost.sort_values('total_cost', ascending=False)
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('各门店成本对比', '各门店成本率对比')
        )
        
        colors = px.colors.qualitative.Set3
        
        fig.add_trace(
            go.Bar(
                x=store_cost['store_name'],
                y=store_cost['total_cost'],
                text=[f'¥{v:,.0f}' for v in store_cost['total_cost']],
                textposition='auto',
                marker_color=colors[:len(store_cost)],
                name='成本'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=store_cost['store_name'],
                y=store_cost['cost_ratio'] * 100,
                text=[f'{v:.1f}%' for v in store_cost['cost_ratio'] * 100],
                textposition='auto',
                marker_color=['#E74C3C' if v > 0.7 else '#F39C12' if v > 0.6 else '#27AE60' for v in store_cost['cost_ratio']],
                name='成本率'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def cost_ratio_analysis_chart(self) -> go.Figure:
        cost_ratios = {
            '食材成本率': self.cost_data['food_cost_ratio'].mean(),
            '人工成本率': self.cost_data['labor_cost_ratio'].mean(),
            '租金成本率': self.cost_data['rent_cost_ratio'].mean(),
            '水电成本率': self.cost_data['utility_cost_ratio'].mean(),
            '营销成本率': self.cost_data['marketing_cost_ratio'].mean(),
            '其他成本率': self.cost_data['other_cost_ratio'].mean()
        }
        
        ratios_df = pd.DataFrame({
            'cost_type': list(cost_ratios.keys()),
            'ratio': list(cost_ratios.values())
        })
        
        ratios_df = ratios_df.sort_values('ratio', ascending=False)
        
        fig = go.Figure()
        
        benchmark_ratios = {
            '食材成本率': 0.32,
            '人工成本率': 0.22,
            '租金成本率': 0.10,
            '水电成本率': 0.05,
            '营销成本率': 0.03,
            '其他成本率': 0.03
        }
        
        fig.add_trace(
            go.Bar(
                x=ratios_df['cost_type'],
                y=ratios_df['ratio'] * 100,
                text=[f'{v:.1f}%' for v in ratios_df['ratio'] * 100],
                textposition='auto',
                marker_color=[
                    '#E74C3C' if ratios_df.iloc[i]['ratio'] > benchmark_ratios.get(ratios_df.iloc[i]['cost_type'], 0) 
                    else '#27AE60'
                    for i in range(len(ratios_df))
                ],
                name='实际成本率'
            )
        )
        
        fig.add_trace(
            go.Scatter(
                x=ratios_df['cost_type'],
                y=[benchmark_ratios.get(ct, 0) * 100 for ct in ratios_df['cost_type']],
                mode='markers',
                marker=dict(color='#3498DB', size=10, symbol='diamond'),
                name='行业基准'
            )
        )
        
        fig.update_layout(
            title={
                'text': '各成本项占营收比例分析（与行业基准对比）',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='成本类型',
            yaxis_title='占营收比例 (%)',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def render(self):
        st.markdown("""
        <div style='background: linear-gradient(90deg, #1a1a2e 0%, #16213e 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
            <h1 style='color: #00d4ff; text-align: center; font-size: 2.5em; margin: 0;'>💰 成本分析大屏</h1>
            <p style='color: #a0a0a0; text-align: center; margin: 10px 0 0 0;'>分析成本构成与盈利效率</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        fig_cost, fig_revenue, fig_gross_margin, fig_net_margin = self.render_kpi_metrics()
        
        with col1:
            st.plotly_chart(fig_cost, use_container_width=True)
        
        with col2:
            st.plotly_chart(fig_revenue, use_container_width=True)
        
        with col3:
            st.plotly_chart(fig_gross_margin, use_container_width=True)
        
        with col4:
            st.plotly_chart(fig_net_margin, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.cost_structure_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.labor_cost_detail_chart(), use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.cost_trend_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.store_cost_comparison_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.plotly_chart(self.cost_ratio_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.subheader('📋 成本数据明细")
        with st.expander("查看详细数据"):
            display_cols = [
                'date', 'store_name', 'total_revenue', 'total_cost',
                'food_cost', 'labor_cost', 'rent_cost', 'utility_cost',
                'marketing_cost', 'other_cost', 'cost_ratio',
                'gross_margin', 'net_margin'
            ]
            st.dataframe(
                self.cost_data[display_cols].sort_values('date', ascending=False).head(50),
                use_container_width=True
            )
