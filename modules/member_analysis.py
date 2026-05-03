import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np

class MemberAnalysis:
    def __init__(self, data: pd.DataFrame, stores: pd.DataFrame):
        self.member_data = data.copy()
        self.stores = stores.copy()
        
    def calculate_kpi(self) -> dict:
        total_members = len(self.member_data)
        total_consumption = self.member_data['total_consumption'].sum()
        avg_consumption = self.member_data['avg_consumption_per_order'].mean()
        avg_repurchase_rate = self.member_data['repurchase_rate'].mean()
        
        active_members = len(self.member_data[self.member_data['activity_level'].isin(['高活跃', '中活跃'])])
        active_rate = active_members / total_members if total_members > 0 else 0
        
        churn_members = len(self.member_data[self.member_data['activity_level'] == '流失'])
        
        return {
            'total_members': total_members,
            'total_consumption': total_consumption,
            'avg_consumption': avg_consumption,
            'avg_repurchase_rate': avg_repurchase_rate,
            'active_members': active_members,
            'active_rate': active_rate,
            'churn_members': churn_members
        }
    
    def render_kpi_metrics(self) -> tuple:
        kpis = self.calculate_kpi()
        
        fig_total = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_members'],
            number={'valueformat': ',', 'font': {'size': 36}},
            title={'text': "会员总数"}
        ))
        
        fig_consumption = go.Figure(go.Indicator(
            mode="number",
            value=kpis['total_consumption'],
            number={'prefix': '¥', 'valueformat': ',', 'font': {'size': 36}},
            title={'text': "会员消费总额"}
        ))
        
        fig_active_rate = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['active_rate'] * 100,
            number={'suffix': '%', 'valueformat': '.1f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': '#E74C3C'},
                'steps': [
                    {'range': [0, 30], 'color': '#E74C3C'},
                    {'range': [30, 60], 'color': '#F39C12'},
                    {'range': [60, 100], 'color': '#27AE60'}
                ]
            },
            title={'text': "会员活跃率"}
        ))
        
        fig_repurchase = go.Figure(go.Indicator(
            mode="gauge+number",
            value=kpis['avg_repurchase_rate'] * 100,
            number={'suffix': '%', 'valueformat': '.1f', 'font': {'size': 36}},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': '#9B59B6'},
                'steps': [
                    {'range': [0, 30], 'color': '#E74C3C'},
                    {'range': [30, 60], 'color': '#F39C12'},
                    {'range': [60, 100], 'color': '#27AE60'}
                ]
            },
            title={'text': "平均复购率"}
        ))
        
        return fig_total, fig_consumption, fig_active_rate, fig_repurchase
    
    def member_level_distribution_chart(self) -> go.Figure:
        level_data = self.member_data.groupby('member_level').agg({
            'member_id': 'count',
            'total_consumption': 'sum',
            'avg_consumption_per_order': 'mean'
        }).reset_index()
        
        level_order = ['普通会员', '银卡会员', '金卡会员', '钻石会员']
        level_data['member_level'] = pd.Categorical(level_data['member_level'], categories=level_order, ordered=True)
        level_data = level_data.sort_values('member_level')
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "pie"}, {"type": "bar"}]],
            subplot_titles=('会员等级分布', '各等级消费金额')
        )
        
        level_colors = {
            '普通会员': '#95A5A6',
            '银卡会员': '#BDC3C7',
            '金卡会员': '#F39C12',
            '钻石会员': '#E74C3C'
        }
        
        fig.add_trace(
            go.Pie(
                labels=level_data['member_level'],
                values=level_data['member_id'],
                marker_colors=[level_colors[level] for level in level_data['member_level']],
                textinfo='label+percent+value',
                textfont={'size': 12},
                hole=0.4
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=level_data['member_level'],
                y=level_data['total_consumption'],
                text=[f'¥{v:,.0f}' for v in level_data['total_consumption']],
                textposition='auto',
                marker_color=[level_colors[level] for level in level_data['member_level']],
                name='消费金额'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def activity_level_analysis_chart(self) -> go.Figure:
        activity_data = self.member_data.groupby('activity_level').agg({
            'member_id': 'count',
            'total_consumption': 'sum',
            'repurchase_rate': 'mean'
        }).reset_index()
        
        activity_order = ['高活跃', '中活跃', '低活跃', '流失']
        activity_data['activity_level'] = pd.Categorical(activity_data['activity_level'], categories=activity_order, ordered=True)
        activity_data = activity_data.sort_values('activity_level')
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "funnel"}, {"type": "bar"}]],
            subplot_titles=('会员活跃度漏斗', '各活跃度消费对比')
        )
        
        activity_colors = {
            '高活跃': '#27AE60',
            '中活跃': '#3498DB',
            '低活跃': '#F39C12',
            '流失': '#E74C3C'
        }
        
        fig.add_trace(
            go.Funnel(
                y=activity_data['activity_level'],
                x=activity_data['member_id'],
                textinfo='value+percent initial',
                marker={'color': [activity_colors[level] for level in activity_data['activity_level']]},
                name='会员数'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=activity_data['activity_level'],
                y=activity_data['total_consumption'],
                text=[f'¥{v:,.0f}' for v in activity_data['total_consumption']],
                textposition='auto',
                marker_color=[activity_colors[level] for level in activity_data['activity_level']],
                name='消费金额'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=400,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def age_gender_distribution_chart(self) -> go.Figure:
        age_gender_data = self.member_data.groupby(['age_group', 'gender']).agg({
            'member_id': 'count',
            'total_consumption': 'sum'
        }).reset_index()
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('会员年龄分布', '会员性别分布')
        )
        
        age_data = age_gender_data.groupby('age_group')['member_id'].sum().reset_index()
        age_order = ['18-25岁', '26-35岁', '36-45岁', '46-55岁']
        age_data['age_group'] = pd.Categorical(age_data['age_group'], categories=age_order, ordered=True)
        age_data = age_data.sort_values('age_group')
        
        fig.add_trace(
            go.Bar(
                x=age_data['age_group'],
                y=age_data['member_id'],
                text=[f'{v:,.0f}人' for v in age_data['member_id']],
                textposition='auto',
                marker_color=px.colors.qualitative.Set3,
                name='会员数'
            ),
            row=1, col=1
        )
        
        gender_data = age_gender_data.groupby('gender')['member_id'].sum().reset_index()
        
        fig.add_trace(
            go.Pie(
                labels=gender_data['gender'],
                values=gender_data['member_id'],
                marker_colors=['#3498DB', '#E91E63'],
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
    
    def consumption_analysis_chart(self) -> go.Figure:
        fig = make_subplots(rows=2, cols=2, subplot_titles=('消费次数分布', '客单价分布', '消费次数vs消费金额', '优惠券使用率'))
        
        fig.add_trace(
            go.Histogram(
                x=self.member_data['consumption_count'],
                nbinsx=20,
                marker_color='#3498DB',
                opacity=0.7,
                name='消费次数'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Histogram(
                x=self.member_data['avg_consumption_per_order'],
                nbinsx=20,
                marker_color='#27AE60',
                opacity=0.7,
                name='客单价'
            ),
            row=1, col=2
        )
        
        fig.add_trace(
            go.Scatter(
                x=self.member_data['consumption_count'],
                y=self.member_data['total_consumption'],
                mode='markers',
                marker=dict(
                    size=8,
                    color=self.member_data['activity_level'].map({
                        '高活跃': '#27AE60',
                        '中活跃': '#3498DB',
                        '低活跃': '#F39C12',
                        '流失': '#E74C3C'
                    }),
                    opacity=0.6
                ),
                name='会员'
            ),
            row=2, col=1
        )
        
        coupon_data = self.member_data.groupby('member_level').agg({
            'coupon_usage_rate': 'mean'
        }).reset_index()
        
        level_order = ['普通会员', '银卡会员', '金卡会员', '钻石会员']
        coupon_data['member_level'] = pd.Categorical(coupon_data['member_level'], categories=level_order, ordered=True)
        coupon_data = coupon_data.sort_values('member_level')
        
        fig.add_trace(
            go.Bar(
                x=coupon_data['member_level'],
                y=coupon_data['coupon_usage_rate'] * 100,
                text=[f'{v:.1f}%' for v in coupon_data['coupon_usage_rate'] * 100],
                textposition='auto',
                marker_color=['#95A5A6', '#BDC3C7', '#F39C12', '#E74C3C'],
                name='优惠券使用率'
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            height=600,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def member_value_segmentation_chart(self) -> go.Figure:
        self.member_data['R_score'] = pd.qcut(self.member_data['days_since_last_consumption'], 5, labels=[5, 4, 3, 2, 1])
        self.member_data['F_score'] = pd.qcut(self.member_data['consumption_count'], 5, labels=[1, 2, 3, 4, 5])
        self.member_data['M_score'] = pd.qcut(self.member_data['total_consumption'], 5, labels=[1, 2, 3, 4, 5])
        
        self.member_data['R_score'] = self.member_data['R_score'].astype(int)
        self.member_data['F_score'] = self.member_data['F_score'].astype(int)
        self.member_data['M_score'] = self.member_data['M_score'].astype(int)
        
        self.member_data['RFM_total'] = self.member_data['R_score'] + self.member_data['F_score'] + self.member_data['M_score']
        
        def classify_member(row):
            if row['R_score'] >= 4 and row['F_score'] >= 4 and row['M_score'] >= 4:
                return '重要价值会员'
            elif row['R_score'] >= 4 and row['F_score'] <= 2 and row['M_score'] >= 4:
                return '重要发展会员'
            elif row['R_score'] <= 2 and row['F_score'] >= 4 and row['M_score'] >= 4:
                return '重要挽留会员'
            elif row['R_score'] >= 4 and row['F_score'] >= 4 and row['M_score'] <= 2:
                return '一般价值会员'
            elif row['R_score'] <= 2:
                return '流失会员'
            else:
                return '一般会员'
        
        self.member_data['member_segment'] = self.member_data.apply(classify_member, axis=1)
        
        segment_data = self.member_data.groupby('member_segment').agg({
            'member_id': 'count',
            'total_consumption': 'sum'
        }).reset_index()
        
        segment_colors = {
            '重要价值会员': '#27AE60',
            '重要发展会员': '#3498DB',
            '重要挽留会员': '#F39C12',
            '一般价值会员': '#9B59B6',
            '流失会员': '#E74C3C',
            '一般会员': '#95A5A6'
        }
        
        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "treemap"}, {"type": "bar"}]],
            subplot_titles=('会员价值分层', '各分层消费贡献')
        )
        
        fig.add_trace(
            go.Treemap(
                labels=segment_data['member_segment'],
                parents=[''] * len(segment_data),
                values=segment_data['member_id'],
                marker_colors=[segment_colors.get(seg, '#95A5A6') for seg in segment_data['member_segment']],
                textinfo='label+value+percent root'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=segment_data['member_segment'],
                y=segment_data['total_consumption'],
                text=[f'¥{v:,.0f}' for v in segment_data['total_consumption']],
                textposition='auto',
                marker_color=[segment_colors.get(seg, '#95A5A6') for seg in segment_data['member_segment']],
                name='消费金额'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            height=450,
            showlegend=False,
            template='plotly_white'
        )
        
        return fig
    
    def render(self):
        st.markdown("""
        <div style='background: linear-gradient(90deg, #1a1a2e 0%, #16213e 100%); padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
            <h1 style='color: #00d4ff; text-align: center; font-size: 2.5em; margin: 0;'>👤 会员分析大屏</h1>
            <p style='color: #a0a0a0; text-align: center; margin: 10px 0 0 0;'>分析会员价值与行为特征</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        fig_total, fig_consumption, fig_active_rate, fig_repurchase = self.render_kpi_metrics()
        
        with col1:
            st.plotly_chart(fig_total, use_container_width=True)
        
        with col2:
            st.plotly_chart(fig_consumption, use_container_width=True)
        
        with col3:
            st.plotly_chart(fig_active_rate, use_container_width=True)
        
        with col4:
            st.plotly_chart(fig_repurchase, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.member_level_distribution_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.activity_level_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(self.age_gender_distribution_chart(), use_container_width=True)
        
        with col2:
            st.plotly_chart(self.member_value_segmentation_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.plotly_chart(self.consumption_analysis_chart(), use_container_width=True)
        
        st.markdown("---")
        
        st.subheader('📋 会员数据明细")
        with st.expander("查看详细数据"):
            display_cols = [
                'member_id', 'member_name', 'member_level', 'gender', 'age_group',
                'register_date', 'total_consumption', 'consumption_count',
                'avg_consumption_per_order', 'activity_level', 'repurchase_rate',
                'points_balance', 'coupon_usage_rate'
            ]
            st.dataframe(
                self.member_data[display_cols].sort_values('total_consumption', ascending=False).head(50),
                use_container_width=True
            )
