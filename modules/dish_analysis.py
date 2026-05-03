import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

class DishAnalysis:
    def __init__(self, data: pd.DataFrame, stores: pd.DataFrame):
        self.dish_data = data.copy()
        self.stores = stores.copy()
        self.dish_data['date'] = pd.to_datetime(self.dish_data['date'])
        
    def calculate_kpi(self) -> dict:
        total_sales = self.dish_data['sales_amount'].sum()
        total_orders = self.dish_data['sales_count'].sum()
        avg_good_rate = self.dish_data['good_rate'].mean()
        avg_gross_margin = self.dish_data['gross_margin'].mean()
        
        popular_dishes = self.dish_data.groupby('dish_name')['sales_count'].sum().nlargest(3).index.tolist()
        
        return {
            'total_sales': total_sales,
            'total_orders': total_orders,
            'avg_good_rate': avg_good_rate,
            'avg_gross_margin': avg_gross_margin,
            'popular_dishes': popular_dishes
        }
    
    def render_kpi_metrics(self) -> tuple:
        kpis = self.calculate_kpi()
        
        fig_sales = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_sales'],
            number={'prefix': '¥', 'valueformat': ',', 'font': {'size': 36}},
            title={'text': "菜品总营收"}
        ))
        
        fig_orders = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_orders'],
            number={'valueformat': ',', 'font': {'size': 36}},
            title={'text': "菜品总销量"}
        ))
        
        fig_good_rate = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['avg_good_rate'] * 100,
            number={'suffix': '%', 'valueformat': '.1f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': '#27AE60'},
                'steps': [
                    {'range': [0, 60], 'color': '#E74C3C'},
                    {'range': [60, 80], 'color': '#F39C12'},
                    {'range': [80, 100], 'color': '#27AE60'}
                ]
            },
            title={'text': "平均好评率"}
        ))
        
        fig_margin = go.Figure(go.Indicator(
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
            title={'text': "平均毛利率"}
        ))
        
        return fig_sales, fig_orders, fig_good_rate, fig_margin
    
    def category_sales_chart(self) -> go.Figure:
        category_data = self.dish_data.groupby('category').agg({
            'sales_count': 'sum',
            'sales_amount': 'sum',
            'gross_profit': 'sum'
        }).reset_index()
        
        category_data = category_data.sort_values('sales_amount', ascending=False)
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "bar"}, {"type": "pie"}]],
            subplot_titles=('各品类销售金额', '各品类销量占比')
        )
        
        colors = px.colors.qualitative.Set3
        
        fig.add_trace(
            go.Bar(
                x=category_data['category'],
                y=category_data['sales_amount'],
                text=[f'¥{v:,.0f}' for v in category_data['sales_amount']],
                textposition='auto',
                marker_color=colors[:len(category_data)],
                name='销售金额'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Pie(
                labels=category_data['category'],
                values=category_data['sales_count'],
                marker_colors=colors[:len(category_data)],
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
    
    def top_dishes_chart(self) -> go.Figure:
        dish_data = self.dish_data.groupby(['dish_name', 'category']).agg({
            'sales_count': 'sum',
            'sales_amount': 'sum',
            'gross_margin': 'mean',
            'good_rate': 'mean'
        }).reset_index()
        
        top_dishes = dish_data.nlargest(10, 'sales_amount')
        top_dishes = top_dishes.sort_values('sales_amount', ascending=True)
        
        fig = make_subplots(rows=1, cols=2, subplot_titles=('销售额TOP10菜品', '销量TOP10菜品'))
        
        colors_by_category = {
            '热菜': '#E74C3C',
            '凉菜': '#3498DB',
            '主食': '#27AE60',
            '汤品': '#9B59B6',
            '饮品': '#F39C12',
            '甜点': '#E91E63'
        }
        
        bar_colors_1 = [colors_by_category.get(cat, '#95A5A6') for cat in top_dishes['category']]
        
        fig.add_trace(
            go.Bar(
                y=top_dishes['dish_name'],
                x=top_dishes['sales_amount'],
                orientation='h',
                text=[f'¥{v:,.0f}' for v in top_dishes['sales_amount']],
                textposition='auto',
                marker_color=bar_colors_1,
                name='销售额'
            ),
            row=1, col=1
        )
        
        top_dishes_qty = dish_data.nlargest(10, 'sales_count')
        top_dishes_qty = top_dishes_qty.sort_values('sales_count', ascending=True)
        
        bar_colors_2 = [colors_by_category.get(cat, '#95A5A6') for cat in top_dishes_qty['category']]
        
        fig.add_trace(
            go.Bar(
                y=top_dishes_qty['dish_name'],
                x=top_dishes_qty['sales_count'],
                orientation='h',
                text=[f'{v:,.0f}份' for v in top_dishes_qty['sales_count']],
                textposition='auto',
                marker_color=bar_colors_2,
                name='销量'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=450,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def dish_margin_analysis_chart(self) -> go.Figure:
        dish_summary = self.dish_data.groupby('dish_name').agg({
            'sales_amount': 'sum',
            'gross_margin': 'mean',
            'sales_count': 'sum',
            'good_rate': 'mean'
        }).reset_index()
        
        fig = px.scatter(
            dish_summary,
            x='gross_margin',
            y='sales_amount',
            size='sales_count',
            color='good_rate',
            hover_name='dish_name',
            hover_data={
                'sales_amount': ':,.0f',
                'gross_margin': ':.2%',
                'sales_count': ':,.0f',
                'good_rate': ':.2%'
            },
            labels={
                'gross_margin': '毛利率',
                'sales_amount': '销售金额',
                'sales_count': '销量',
                'good_rate': '好评率'
            },
            color_continuous_scale=['#E74C3C', '#F39C12', '#27AE60'],
            size_max=40
        )
        
        fig.add_hline(
            y=dish_summary['sales_amount'].median(),
            line_dash='dash',
            line_color='gray',
            annotation_text='销售额中位数'
        )
        
        fig.add_vline(
            x=dish_summary['gross_margin'].median(),
            line_dash='dash',
            line_color='gray',
            annotation_text='毛利率中位数'
        )
        
        fig.add_annotation(
            x=dish_summary['gross_margin'].max(),
            y=dish_summary['sales_amount'].max(),
            text='明星菜品<br>(高毛利高销量)',
            showarrow=False,
            font=dict(size=12, color='#27AE60'),
            xanchor='right'
        )
        
        fig.add_annotation(
            x=dish_summary['gross_margin'].min(),
            y=dish_summary['sales_amount'].min(),
            text='问题菜品<br>(低毛利低销量)',
            showarrow=False,
            font=dict(size=12, color='#E74C3C'),
            xanchor='left'
        )
        
        fig.update_layout(
            title={
                'text': '菜品波士顿矩阵分析（毛利vs销量vs好评率）',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            height=500,
            template='plotly_white'
        )
        
        fig.update_traces(marker=dict(opacity=0.7, line=dict(width=1, color='DarkSlateGrey')))
        
        return fig
    
    def review_analysis_chart(self) -> go.Figure:
        review_data = self.dish_data.groupby('category').agg({
            'good_rate': 'mean',
            'bad_rate': 'mean',
            'good_reviews': 'sum',
            'bad_reviews': 'sum'
        }).reset_index()
        
        review_data = review_data.sort_values('good_rate', ascending=False)
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "bar"}, {"type": "polar"}]],
            subplot_titles=('各品类好评率对比', '菜品雷达图分析')
        )
        
        fig.add_trace(
            go.Bar(
                x=review_data['category'],
                y=review_data['good_rate'] * 100,
                text=[f'{v:.1f}%' for v in review_data['good_rate'] * 100],
                textposition='auto',
                marker_color=['#27AE60' if v >= 0.85 else '#F39C12' if v >= 0.7 else '#E74C3C' for v in review_data['good_rate']],
                name='好评率'
            ),
            row=1, col=1
        )
        
        radar_categories = ['热菜', '凉菜', '主食', '汤品', '饮品', '甜点']
        
        radar_data = self.dish_data[self.dish_data['category'].isin(radar_categories)]
        radar_summary = radar_data.groupby('category').agg({
            'gross_margin': 'mean',
            'good_rate': 'mean',
            'repurchase_rate': 'mean',
            'recommendation_score': 'mean'
        }).reset_index()
        
        fig.add_trace(
            go.Scatterpolar(
                r=[radar_summary[radar_summary['category'] == cat]['gross_margin'].values[0] * 100 for cat in radar_categories],
                theta=radar_categories,
                fill='toself',
                name='毛利率',
                line=dict(color='#3498DB')
            ),
            row=1, col=2
        )
        
        fig.add_trace(
            go.Scatterpolar(
                r=[radar_summary[radar_summary['category'] == cat]['good_rate'].values[0] * 100 for cat in radar_categories],
                theta=radar_categories,
                fill='toself',
                name='好评率',
                line=dict(color='#27AE60')
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=450,
            showlegend=True,
            template='plotly_white',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        return fig
    
    def new_popular_dish_chart(self) -> go.Figure:
        latest_date = self.dish_data['date'].max()
        latest_dishes = self.dish_data[self.dish_data['date'] == latest_date]
        
        popular_dishes = latest_dishes[latest_dishes['is_popular'] == True]
        new_dishes = latest_dishes[latest_dishes['is_new'] == True]
        
        popular_count = len(popular_dishes['dish_name'].unique())
        new_count = len(new_dishes['dish_name'].unique())
        
        fig = go.Figure()
        
        fig.add_trace(go.Indicator(
            mode="number",
            value=popular_count,
            domain={'x': [0, 0.5], 'y': [0, 1]},
            number={'valueformat': ',', 'font': {'size': 36, 'color': '#E74C3C'}},
            title={'text': "热门菜品数"}
        ))
        
        fig.add_trace(go.Indicator(
            mode="number",
            value=new_count,
            domain={'x': [0.5, 1], 'y': [0, 1]},
            number={'valueformat': ',', 'font': {'size': 36, 'color': '#3498DB'}},
            title={'text': "新品菜品数"}
        ))
        
        fig.update_layout(
            grid={'rows': 1, 'columns': 2, 'pattern': "independent"},
            height=300,
            template='plotly_white'
        )
        
        return fig
    
    def dish_trend_chart(self) -> go.Figure:
        daily_dish = self.dish_data.groupby('date').agg({
            'sales_count': 'sum',
            'sales_amount': 'sum',
            'gross_margin': 'mean'
        }).reset_index()
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(
                x=daily_dish['date'],
                y=daily_dish['sales_amount'],
                mode='lines',
                name='销售金额',
                line=dict(color='#3498DB', width=3)
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Bar(
                x=daily_dish['date'],
                y=daily_dish['sales_count'],
                name='销量',
                opacity=0.6,
                marker_color='#27AE60'
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title={
                'text': '菜品销售趋势',
                'y': 0.95,
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis_title='日期',
            yaxis_title='销售金额 (¥)',
            yaxis2_title='销量',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    def render(self):
        st.markdown("""
        <div style='background: linear-gradient(90deg, #1a1a2e 0%, #16213e 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
            <h1 style='color: #00d4ff; text-align: center; font-size: 2.5em; margin: 0;'>🍽️ 菜品分析大屏</h1>
            <p style='color: #a0a0a0; text-align: center; margin: 10px 0 0 0;'>分析菜品销售表现与顾客偏好</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        fig_sales, fig_orders, fig_good_rate, fig_margin = self.render_kpi_metrics()
        
        with col1:
            st.plotly_chart(fig_sales, use_container_width=True)
        
        with col2:
            st.plotly_chart(fig_orders, use_container_width=True)
        
        with col3:
            st.plotly_chart(fig_good_rate, use_container_width=True)
        
        with col4:
            st.plotly_chart(fig_margin, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.category_sales_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.dish_trend_chart(), use_container_width=True)
        
        st.plotly_chart(self.top_dishes_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.plotly_chart(self.dish_margin_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.review_analysis_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.new_popular_dish_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.subheader('📋 菜品数据明细")
        with st.expander("查看详细数据"):
            display_cols = [
                'dish_name', 'category', 'price', 'cost', 'gross_margin',
                'sales_count', 'sales_amount', 'good_rate', 'bad_rate',
                'repurchase_rate', 'is_popular', 'is_new'
            ]
            
            summary_data = self.dish_data.groupby(['dish_name', 'category']).agg({
                'price': 'first',
                'cost': 'first',
                'gross_margin': 'mean',
                'sales_count': 'sum',
                'sales_amount': 'sum',
                'good_rate': 'mean',
                'bad_rate': 'mean',
                'repurchase_rate': 'mean',
                'is_popular': 'first',
                'is_new': 'first'
            }).reset_index()
            
            st.dataframe(
                summary_data.sort_values('sales_amount', ascending=False).head(50),
                use_container_width=True
            )
