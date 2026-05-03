import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

class EmployeeAnalysis:
    def __init__(self, data: pd.DataFrame, stores: pd.DataFrame):
        self.employee_data = data.copy()
        self.stores = stores.copy()
        
    def calculate_kpi(self) -> dict:
        total_employees = len(self.employee_data)
        total_salary = self.employee_data['total_salary'].sum()
        avg_salary = self.employee_data['total_salary'].mean()
        avg_performance = self.employee_data['performance_score'].mean()
        
        on_duty = len(self.employee_data[self.employee_data['is_on_duty'] == True])
        attendance_rate = on_duty / total_employees if total_employees > 0 else 0
        
        return {
            'total_employees': total_employees,
            'total_salary': total_salary,
            'avg_salary': avg_salary,
            'avg_performance': avg_performance,
            'on_duty': on_duty,
            'attendance_rate': attendance_rate
        }
    
    def render_kpi_metrics(self) -> tuple:
        kpis = self.calculate_kpi()
        
        fig_total = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_employees'],
            number={'valueformat': ',', 'font': {'size': 36}},
            title={'text': "员工总数"}
        ))
        
        fig_salary = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_salary'],
            number={'prefix': '¥', 'valueformat': ',', 'font': {'size': 30}},
            title={'text': "月度工资总额"}
        ))
        
        fig_performance = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['avg_performance'],
            number={'valueformat': '.1f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': '#9B59B6'},
                'steps': [
                    {'range': [0, 60], 'color': '#E74C3C'},
                    {'range': [60, 80], 'color': '#F39C12'},
                    {'range': [80, 100], 'color': '#27AE60'}
                ]
            },
            title={'text': "平均绩效评分"}
        ))
        
        fig_attendance = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['attendance_rate'] * 100,
            number={'suffix': '%', 'valueformat': '.1f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': '#3498DB'},
                'steps': [
                    {'range': [0, 70], 'color': '#E74C3C'},
                    {'range': [70, 90], 'color': '#F39C12'},
                    {'range': [90, 100], 'color': '#27AE60'}
                ]
            },
            title={'text': "出勤率"}
        ))
        
        return fig_total, fig_salary, fig_performance, fig_attendance
    
    def position_distribution_chart(self) -> go.Figure:
        position_data = self.employee_data.groupby('position').agg({
            'employee_id': 'count',
            'total_salary': 'sum',
            'avg_salary': 'mean',
            'performance_score': 'mean'
        }).reset_index()
        
        position_order = ['店长', '厨师长', '厨师', '服务员', '收银员', '保洁员']
        position_data['position'] = pd.Categorical(position_data['position'], categories=position_order, ordered=True)
        position_data = position_data.sort_values('position')
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "bar"}, {"type": "pie"}]],
            subplot_titles=('各岗位人数分布', '各岗位工资占比')
        )
        
        position_colors = {
            '店长': '#E74C3C',
            '厨师长': '#E67E22',
            '厨师': '#F39C12',
            '服务员': '#3498DB',
            '收银员': '#9B59B6',
            '保洁员': '#95A5A6'
        }
        
        colors = [position_colors.get(p, '#95A5A6') for p in position_data['position']]
        
        fig.add_trace(
            go.Bar(
                x=position_data['position'],
                y=position_data['employee_id'],
                text=[f'{v:,.0f}人' for v in position_data['employee_id']],
                textposition='auto',
                marker_color=colors,
                name='人数'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Pie(
                labels=position_data['position'],
                values=position_data['total_salary'],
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
    
    def performance_analysis_chart(self) -> go.Figure:
        performance_levels = self.employee_data['performance_level'].value_counts().reset_index()
        performance_levels.columns = ['level', 'count']
        
        level_order = ['优秀', '良好', '合格', '待改进']
        performance_levels['level'] = pd.Categorical(performance_levels['level'], categories=level_order, ordered=True)
        performance_levels = performance_levels.sort_values('level')
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('绩效等级分布', '各岗位平均绩效评分')
        )
        
        level_colors = {
            '优秀': '#27AE60',
            '良好': '#3498DB',
            '合格': '#F39C12',
            '待改进': '#E74C3C'
        }
        
        colors = [level_colors.get(l, '#95A5A6') for l in performance_levels['level']]
        
        fig.add_trace(
            go.Bar(
                x=performance_levels['level'],
                y=performance_levels['count'],
                text=[f'{v:,.0f}人' for v in performance_levels['count']],
                textposition='auto',
                marker_color=colors,
                name='人数'
            ),
            row=1, col=1
        )
        
        position_performance = self.employee_data.groupby('position')['performance_score'].mean().reset_index()
        position_order = ['店长', '厨师长', '厨师', '服务员', '收银员', '保洁员']
        position_performance['position'] = pd.Categorical(position_performance['position'], categories=position_order, ordered=True)
        position_performance = position_performance.sort_values('position')
        
        fig.add_trace(
            go.Bar(
                x=position_performance['position'],
                y=position_performance['performance_score'],
                text=[f'{v:.1f}分' for v in position_performance['performance_score']],
                textposition='auto',
                marker_color=['#27AE60' if v >= 90 else '#3498DB' if v >= 80 else '#F39C12' if v >= 70 else '#E74C3C' for v in position_performance['performance_score']],
                name='绩效评分'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def salary_analysis_chart(self) -> go.Figure:
        position_salary = self.employee_data.groupby('position').agg({
            'base_salary': 'mean',
            'performance_bonus': 'mean',
            'total_salary': 'mean'
        }).reset_index()
        
        position_order = ['店长', '厨师长', '厨师', '服务员', '收银员', '保洁员']
        position_salary['position'] = pd.Categorical(position_salary['position'], categories=position_order, ordered=True)
        position_salary = position_salary.sort_values('position')
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('各岗位薪资构成', '薪资分布直方图')
        )
        
        fig.add_trace(
            go.Bar(
                x=position_salary['position'],
                y=position_salary['base_salary'],
                name='基本工资',
                marker_color='#3498DB'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=position_salary['position'],
                y=position_salary['performance_bonus'],
                name='绩效奖金',
                marker_color='#27AE60'
            ),
            row=1, col=1
        )
        
        fig.update_layout(
            barmode='stack',
            height=400,
            template='plotly_white',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        fig.add_trace(
            go.Histogram(
                x=self.employee_data['total_salary'],
                nbinsx=15,
                marker_color='#9B59B6',
                opacity=0.7,
                name='薪资分布'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=True,
            template='plotly_white'
        )
        
        return fig
    
    def review_analysis_chart(self) -> go.Figure:
        position_review = self.employee_data.groupby('position').agg({
            'good_review_rate': 'mean',
            'bad_review_rate': 'mean',
            'customers_served': 'sum'
        }).reset_index()
        
        position_order = ['店长', '厨师长', '厨师', '服务员', '收银员', '保洁员']
        position_review['position'] = pd.Categorical(position_review['position'], categories=position_order, ordered=True)
        position_review = position_review.sort_values('position')
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('各岗位好评率对比', '各岗位服务顾客数')
        )
        
        fig.add_trace(
            go.Bar(
                x=position_review['position'],
                y=position_review['good_review_rate'] * 100,
                text=[f'{v:.1f}%' for v in position_review['good_review_rate'] * 100],
                textposition='auto',
                marker_color=['#27AE60' if v >= 0.9 else '#3498DB' if v >= 0.8 else '#F39C12' for v in position_review['good_review_rate']],
                name='好评率'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=position_review['position'],
                y=position_review['customers_served'],
                text=[f'{v:,.0f}人' for v in position_review['customers_served']],
                textposition='auto',
                marker_color=px.colors.qualitative.Set3,
                name='服务顾客数'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def work_years_analysis_chart(self) -> go.Figure:
        self.employee_data['work_years_category'] = pd.cut(
            self.employee_data['work_years'],
            bins=[0, 1, 2, 3, 5, 10],
            labels=['1年以内', '1-2年', '2-3年', '3-5年', '5年以上']
        )
        
        work_years_data = self.employee_data.groupby('work_years_category').agg({
            'employee_id': 'count',
            'total_salary': 'mean',
            'performance_score': 'mean'
        }).reset_index()
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('司龄分布', '司龄与绩效关系')
        )
        
        fig.add_trace(
            go.Pie(
                labels=work_years_data['work_years_category'],
                values=work_years_data['employee_id'],
                marker_colors=px.colors.qualitative.Set3,
                textinfo='label+percent',
                textfont={'size': 12},
                hole=0.4
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=work_years_data['work_years_category'],
                y=work_years_data['performance_score'],
                mode='lines+markers+text',
                text=[f'{v:.1f}分' for v in work_years_data['performance_score']],
                textposition='top center',
                line=dict(color='#E67E22', width=3),
                marker=dict(size=12, color='#E67E22'),
                name='绩效评分'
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
            <h1 style='color: #00d4ff; text-align: center; font-size: 2.5em; margin: 0;'>👥 员工分析大屏</h1>
            <p style='color: #a0a0a0; text-align: center; margin: 10px 0 0 0;'>分析员工绩效与薪酬管理</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        fig_total, fig_salary, fig_performance, fig_attendance = self.render_kpi_metrics()
        
        with col1:
            st.plotly_chart(fig_total, use_container_width=True)
        
        with col2:
            st.plotly_chart(fig_salary, use_container_width=True)
        
        with col3:
            st.plotly_chart(fig_performance, use_container_width=True)
        
        with col4:
            st.plotly_chart(fig_attendance, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.position_distribution_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.performance_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.salary_analysis_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.review_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.plotly_chart(self.work_years_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.subheader('📋 员工数据明细')
        with st.expander("查看详细数据"):
            display_cols = [
                'employee_name', 'position', 'store_name', 'hire_date', 'work_years',
                'base_salary', 'performance_bonus', 'total_salary', 'performance_score',
                'performance_level', 'good_review_rate', 'customers_served', 'attendance_status'
            ]
            st.dataframe(
                self.employee_data[display_cols].sort_values('performance_score', ascending=False).head(50),
                use_container_width=True
            )
