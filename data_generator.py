import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from typing import Dict, List, Tuple

class DataGenerator:
    def __init__(self, num_stores: int = 3, days: int = 90):
        self.num_stores = num_stores
        self.days = days
        self.random_seed = 42
        np.random.seed(self.random_seed)
        random.seed(self.random_seed)
        
        self.stores = self._generate_stores()
        self.start_date = datetime.now() - timedelta(days=days)
        self.date_range = pd.date_range(start=self.start_date, periods=days, freq='D')
        
    def _generate_stores(self) -> pd.DataFrame:
        store_names = [
            "中心店", "旗舰店", "社区店", "商场店", "美食城店"
        ]
        store_types = ["中心店", "社区店", "商场店"]
        store_locations = ["市中心", "居民区", "商业中心", "写字楼区"]
        
        stores = []
        for i in range(self.num_stores):
            stores.append({
                "store_id": f"STORE{i+1:03d}",
                "store_name": store_names[i % len(store_names)],
                "store_type": store_types[i % len(store_types)],
                "location": store_locations[i % len(store_locations)],
                "area": random.randint(80, 300),
                "opening_date": (datetime.now() - timedelta(days=random.randint(365, 1095))).strftime("%Y-%m-%d"),
                "manager": f"店长{i+1}"
            })
        return pd.DataFrame(stores)
    
    def generate_revenue_data(self) -> pd.DataFrame:
        revenue_data = []
        for date in self.date_range:
            for _, store in self.stores.iterrows():
                base_revenue = random.randint(8000, 25000)
                seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * date.dayofyear / 365)
                weekend_factor = 1.3 if date.dayofweek >= 5 else 1.0
                
                total_revenue = int(base_revenue * seasonal_factor * weekend_factor)
                
                dine_in_ratio = random.uniform(0.55, 0.75)
                takeout_ratio = 1 - dine_in_ratio
                
                dine_in_revenue = int(total_revenue * dine_in_ratio)
                takeout_revenue = int(total_revenue * takeout_ratio)
                
                member_ratio = random.uniform(0.3, 0.5)
                member_revenue = int(total_revenue * member_ratio)
                non_member_revenue = total_revenue - member_revenue
                
                discount_amount = int(total_revenue * random.uniform(0.05, 0.15))
                actual_revenue = total_revenue - discount_amount
                
                order_count = random.randint(80, 250)
                avg_order_value = actual_revenue / order_count if order_count > 0 else 0
                
                payment_methods = {
                    "微信支付": random.uniform(0.4, 0.6),
                    "支付宝": random.uniform(0.25, 0.35),
                    "现金": random.uniform(0.05, 0.15),
                    "会员储值": random.uniform(0.05, 0.15)
                }
                total_ratio = sum(payment_methods.values())
                payment_methods = {k: v/total_ratio for k, v in payment_methods.items()}
                
                revenue_data.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "store_id": store["store_id"],
                    "store_name": store["store_name"],
                    "store_type": store["store_type"],
                    "total_revenue": total_revenue,
                    "dine_in_revenue": dine_in_revenue,
                    "takeout_revenue": takeout_revenue,
                    "member_revenue": member_revenue,
                    "non_member_revenue": non_member_revenue,
                    "discount_amount": discount_amount,
                    "actual_revenue": actual_revenue,
                    "order_count": order_count,
                    "avg_order_value": round(avg_order_value, 2),
                    "customer_count": random.randint(order_count, int(order_count * 1.5)),
                    "per_capita_consumption": round(actual_revenue / (order_count * random.uniform(1.2, 1.8)), 2),
                    "wechat_payment": int(actual_revenue * payment_methods["微信支付"]),
                    "alipay_payment": int(actual_revenue * payment_methods["支付宝"]),
                    "cash_payment": int(actual_revenue * payment_methods["现金"]),
                    "stored_value_payment": int(actual_revenue * payment_methods["会员储值"]),
                    "hourly_revenue_06": int(actual_revenue * 0.02),
                    "hourly_revenue_07": int(actual_revenue * 0.05),
                    "hourly_revenue_08": int(actual_revenue * 0.12),
                    "hourly_revenue_09": int(actual_revenue * 0.08),
                    "hourly_revenue_10": int(actual_revenue * 0.06),
                    "hourly_revenue_11": int(actual_revenue * 0.18),
                    "hourly_revenue_12": int(actual_revenue * 0.25),
                    "hourly_revenue_13": int(actual_revenue * 0.12),
                    "hourly_revenue_14": int(actual_revenue * 0.03),
                    "hourly_revenue_15": int(actual_revenue * 0.02),
                    "hourly_revenue_16": int(actual_revenue * 0.03),
                    "hourly_revenue_17": int(actual_revenue * 0.08),
                    "hourly_revenue_18": int(actual_revenue * 0.22),
                    "hourly_revenue_19": int(actual_revenue * 0.25),
                    "hourly_revenue_20": int(actual_revenue * 0.15),
                    "hourly_revenue_21": int(actual_revenue * 0.08),
                    "hourly_revenue_22": int(actual_revenue * 0.03),
                    "hourly_revenue_23": int(actual_revenue * 0.01)
                })
        
        return pd.DataFrame(revenue_data)
    
    def generate_customer_flow_data(self) -> pd.DataFrame:
        customer_flow_data = []
        for date in self.date_range:
            for _, store in self.stores.iterrows():
                is_weekend = date.dayofweek >= 5
                base_traffic = random.randint(100, 350)
                weekend_factor = 1.4 if is_weekend else 1.0
                seasonal_factor = 1 + 0.15 * np.sin(2 * np.pi * date.dayofyear / 365)
                
                foot_traffic = int(base_traffic * weekend_factor * seasonal_factor)
                conversion_rate = random.uniform(0.65, 0.85)
                customer_count = int(foot_traffic * conversion_rate)
                
                avg_stay_time = random.randint(25, 55)
                table_turnover = random.uniform(2.5, 5.5)
                
                queue_count = random.randint(0, 30) if is_weekend else random.randint(0, 10)
                avg_wait_time = random.randint(5, 25) if queue_count > 0 else 0
                
                age_groups = {
                    "18-25岁": random.uniform(0.25, 0.4),
                    "26-35岁": random.uniform(0.3, 0.45),
                    "36-45岁": random.uniform(0.15, 0.25),
                    "46-55岁": random.uniform(0.05, 0.15),
                    "55岁以上": random.uniform(0.03, 0.1)
                }
                total_age = sum(age_groups.values())
                age_groups = {k: v/total_age for k, v in age_groups.items()}
                
                gender_distribution = {
                    "男性": random.uniform(0.4, 0.55),
                    "女性": 1 - random.uniform(0.4, 0.55)
                }
                
                hourly_data = {}
                for hour in range(6, 24):
                    if 6 <= hour < 9:
                        ratio = random.uniform(0.02, 0.08)
                    elif 9 <= hour < 14:
                        ratio = random.uniform(0.08, 0.15)
                    elif 14 <= hour < 17:
                        ratio = random.uniform(0.02, 0.06)
                    elif 17 <= hour < 22:
                        ratio = random.uniform(0.12, 0.2)
                    else:
                        ratio = random.uniform(0.01, 0.05)
                    hourly_data[f"hourly_traffic_{hour:02d}"] = int(foot_traffic * ratio)
                
                customer_flow_data.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "store_id": store["store_id"],
                    "store_name": store["store_name"],
                    "weekday": date.strftime("%A"),
                    "is_weekend": is_weekend,
                    "foot_traffic": foot_traffic,
                    "customer_count": customer_count,
                    "conversion_rate": round(conversion_rate, 4),
                    "avg_stay_time_minutes": avg_stay_time,
                    "table_turnover_rate": round(table_turnover, 2),
                    "queue_count": queue_count,
                    "avg_wait_time_minutes": avg_wait_time,
                    "age_group_18_25": int(customer_count * age_groups["18-25岁"]),
                    "age_group_26_35": int(customer_count * age_groups["26-35岁"]),
                    "age_group_36_45": int(customer_count * age_groups["36-45岁"]),
                    "age_group_46_55": int(customer_count * age_groups["46-55岁"]),
                    "age_group_55_plus": int(customer_count * age_groups["55岁以上"]),
                    "male_count": int(customer_count * gender_distribution["男性"]),
                    "female_count": int(customer_count * gender_distribution["女性"]),
                    **hourly_data
                })
        
        return pd.DataFrame(customer_flow_data)
    
    def generate_dish_data(self) -> pd.DataFrame:
        dish_categories = ["热菜", "凉菜", "主食", "汤品", "饮品", "甜点"]
        dishes_data = []
        
        dish_details = {
            "热菜": [
                ("宫保鸡丁", 38, 12, 450, 0.68),
                ("红烧排骨", 58, 18, 380, 0.69),
                ("水煮鱼", 68, 22, 520, 0.68),
                ("糖醋里脊", 42, 14, 410, 0.67),
                ("麻婆豆腐", 22, 6, 280, 0.73),
                ("回锅肉", 32, 10, 360, 0.69),
                ("鱼香肉丝", 28, 8, 320, 0.71),
                ("京酱肉丝", 35, 11, 380, 0.69)
            ],
            "凉菜": [
                ("凉拌黄瓜", 16, 4, 120, 0.75),
                ("拍黄瓜", 12, 3, 100, 0.75),
                ("凉拌木耳", 18, 5, 110, 0.72),
                ("口水鸡", 38, 12, 280, 0.68),
                ("夫妻肺片", 42, 14, 320, 0.67)
            ],
            "主食": [
                ("米饭", 3, 0.8, 200, 0.73),
                ("扬州炒饭", 18, 5, 350, 0.72),
                ("蛋炒饭", 15, 4, 320, 0.73),
                ("面条", 16, 4, 280, 0.75),
                ("小笼包", 22, 6, 260, 0.73)
            ],
            "汤品": [
                ("酸辣汤", 18, 5, 180, 0.72),
                ("紫菜蛋花汤", 12, 3, 120, 0.75),
                ("玉米排骨汤", 28, 8, 250, 0.71),
                ("番茄蛋汤", 12, 3, 100, 0.75)
            ],
            "饮品": [
                ("可乐", 6, 1.5, 140, 0.75),
                ("雪碧", 6, 1.5, 140, 0.75),
                ("鲜榨橙汁", 18, 5, 110, 0.72),
                ("酸梅汤", 8, 2, 90, 0.75),
                ("豆浆", 6, 1.5, 80, 0.75)
            ],
            "甜点": [
                ("拔丝地瓜", 22, 6, 280, 0.73),
                ("糖醋里脊", 42, 14, 410, 0.67),
                ("芒果布丁", 16, 4, 150, 0.75),
                ("水果沙拉", 18, 5, 120, 0.72)
            ]
        }
        
        dish_id = 1
        for category in dish_categories:
            for dish_name, price, cost, calories, margin in dish_details[category]:
                for _, store in self.stores.iterrows():
                    for date in self.date_range:
                        sales_count = random.randint(10, 80)
                        base_sales = sales_count * price
                        
                        good_reviews = random.randint(int(sales_count * 0.75), int(sales_count * 0.95))
                        bad_reviews = random.randint(int(sales_count * 0.01), int(sales_count * 0.1))
                        total_reviews = good_reviews + bad_reviews
                        
                        good_rate = good_reviews / total_reviews if total_reviews > 0 else 0.9
                        bad_rate = bad_reviews / total_reviews if total_reviews > 0 else 0.05
                        
                        repurchase_rate = random.uniform(0.15, 0.45)
                        recommendation_score = random.uniform(3.5, 5.0)
                        
                        dishes_data.append({
                            "dish_id": f"DISH{dish_id:05d}",
                            "dish_name": dish_name,
                            "category": category,
                            "store_id": store["store_id"],
                            "store_name": store["store_name"],
                            "date": date.strftime("%Y-%m-%d"),
                            "price": price,
                            "cost": cost,
                            "calories": calories,
                            "gross_margin": margin,
                            "sales_count": sales_count,
                            "sales_amount": round(sales_count * price, 2),
                            "total_cost": round(sales_count * cost, 2),
                            "gross_profit": round(sales_count * (price - cost), 2),
                            "good_reviews": good_reviews,
                            "bad_reviews": bad_reviews,
                            "good_rate": round(good_rate, 4),
                            "bad_rate": round(bad_rate, 4),
                            "repurchase_rate": round(repurchase_rate, 4),
                            "recommendation_score": round(recommendation_score, 2),
                            "is_popular": sales_count > 50,
                            "is_new": random.random() < 0.05
                        })
                dish_id += 1
        
        return pd.DataFrame(dishes_data)
    
    def generate_member_data(self) -> pd.DataFrame:
        member_levels = ["普通会员", "银卡会员", "金卡会员", "钻石会员"]
        member_data = []
        
        for _ in range(500):
            member_id = f"MEM{_+1:06d}"
            level = random.choice(member_levels)
            level_weights = {
                "普通会员": 0.5,
                "银卡会员": 0.3,
                "金卡会员": 0.15,
                "钻石会员": 0.05
            }
            
            register_days_ago = random.randint(30, 730)
            register_date = (datetime.now() - timedelta(days=register_days_ago))
            
            consumption_count = random.randint(1, 150)
            avg_consumption = {
                "普通会员": random.randint(50, 100),
                "银卡会员": random.randint(80, 150),
                "金卡会员": random.randint(120, 250),
                "钻石会员": random.randint(200, 500)
            }
            
            total_consumption = consumption_count * avg_consumption[level]
            last_consumption_days = random.randint(1, 90)
            
            activity_level = "高活跃" if last_consumption_days <= 7 else \
                          "中活跃" if last_consumption_days <= 30 else \
                          "低活跃" if last_consumption_days <= 90 else "流失"
            
            repurchase_rate = {
                "普通会员": random.uniform(0.2, 0.4),
                "银卡会员": random.uniform(0.4, 0.6),
                "金卡会员": random.uniform(0.6, 0.8),
                "钻石会员": random.uniform(0.8, 0.95)
            }
            
            points_balance = random.randint(0, 5000)
            coupons_used = random.randint(0, 20)
            coupons_total = random.randint(coupons_used, coupons_used + 10)
            
            gender = random.choice(["男", "女"])
            age_group = random.choice(["18-25岁", "26-35岁", "36-45岁", "46-55岁"])
            
            preferred_store = self.stores.iloc[random.randint(0, len(self.stores) - 1)]
            
            member_data.append({
                "member_id": member_id,
                "member_name": f"会员{_+1}",
                "member_level": level,
                "gender": gender,
                "age_group": age_group,
                "register_date": register_date.strftime("%Y-%m-%d"),
                "store_id": preferred_store["store_id"],
                "store_name": preferred_store["store_name"],
                "consumption_count": consumption_count,
                "total_consumption": total_consumption,
                "avg_consumption_per_order": round(total_consumption / consumption_count if consumption_count > 0 else 0, 2),
                "last_consumption_date": (datetime.now() - timedelta(days=last_consumption_days)).strftime("%Y-%m-%d"),
                "days_since_last_consumption": last_consumption_days,
                "activity_level": activity_level,
                "repurchase_rate": round(repurchase_rate[level], 4),
                "points_balance": points_balance,
                "coupons_used": coupons_used,
                "coupons_total": coupons_total,
                "coupon_usage_rate": round(coupons_used / coupons_total if coupons_total > 0 else 0, 4)
            })
        
        return pd.DataFrame(member_data)
    
    def generate_inventory_data(self) -> pd.DataFrame:
        inventory_categories = ["肉类", "蔬菜", "海鲜", "调料", "粮油", "酒水", "包装材料"]
        inventory_items = {
            "肉类": [("鸡胸肉", "kg", 15, 25, 5),
                    ("猪肉", "kg", 20, 35, 8),
                    ("牛肉", "kg", 40, 60, 12),
                    ("羊肉", "kg", 35, 55, 10)],
            "蔬菜": [("白菜", "kg", 3, 8, 2),
                    ("土豆", "kg", 2, 6, 1),
                    ("西红柿", "kg", 4, 10, 2),
                    ("黄瓜", "kg", 3, 8, 2)],
            "海鲜": [("鲈鱼", "kg", 30, 50, 10),
                    ("虾", "kg", 40, 65, 12),
                    ("螃蟹", "kg", 60, 100, 20)],
            "调料": [("酱油", "瓶", 8, 15, 3),
                    ("醋", "瓶", 6, 12, 2),
                    ("盐", "袋", 2, 5, 1)],
            "粮油": [("大米", "kg", 3, 8, 2),
                    ("面粉", "kg", 2, 6, 1),
                    ("食用油", "L", 15, 25, 5)],
            "酒水": [("啤酒", "瓶", 3, 8, 2),
                    ("白酒", "瓶", 30, 100, 15),
                    ("红酒", "瓶", 50, 200, 30)],
            "包装材料": [("打包盒", "个", 0.5, 1.5, 0.2),
                         ("打包袋", "个", 0.2, 0.8, 0.1),
                         ("吸管", "个", 0.1, 0.3, 0.05)]
        }
        
        inventory_data = []
        item_id = 1
        
        for category in inventory_categories:
            for item_name, unit, min_price, max_price, cost_price in inventory_items[category]:
                for _, store in self.stores.iterrows():
                    for date in self.date_range:
                        purchase_price = round(random.uniform(min_price * 0.8, max_price * 0.8), 2)
                        selling_price = round(random.uniform(min_price, max_price), 2)
                        
                        safety_stock = random.randint(20, 100)
                        current_stock = random.randint(int(safety_stock * 0.5), int(safety_stock * 2))
                        min_stock = int(safety_stock * 0.3)
                        
                        stock_in = random.randint(0, 50)
                        stock_out = random.randint(5, 40)
                        loss = random.randint(0, 5) if random.random() < 0.3 else 0
                        
                        turnover_rate = random.uniform(2, 8)
                        
                        if current_stock < min_stock:
                            alert_status = "紧急"
                        elif current_stock < safety_stock:
                            alert_status = "预警"
                        else:
                            alert_status = "正常"
                        
                        inventory_data.append({
                            "item_id": f"INV{item_id:06d}",
                            "item_name": item_name,
                            "category": category,
                            "store_id": store["store_id"],
                            "store_name": store["store_name"],
                            "date": date.strftime("%Y-%m-%d"),
                            "unit": unit,
                            "current_stock": current_stock,
                            "safety_stock": safety_stock,
                            "min_stock": min_stock,
                            "purchase_price": purchase_price,
                            "selling_price": selling_price,
                            "stock_in": stock_in,
                            "stock_out": stock_out,
                            "loss": loss,
                            "turnover_rate": round(turnover_rate, 2),
                            "alert_status": alert_status,
                            "stock_value": round(current_stock * purchase_price, 2),
                            "stock_out_value": round(stock_out * selling_price, 2)
                        })
                item_id += 1
        
        return pd.DataFrame(inventory_data)
    
    def generate_cost_data(self) -> pd.DataFrame:
        cost_data = []
        
        for date in self.date_range:
            for _, store in self.stores.iterrows():
                total_revenue = random.randint(8000, 25000)
                seasonal_factor = 1 + 0.2 * np.sin(2 * np.pi * date.dayofyear / 365)
                weekend_factor = 1.3 if date.dayofweek >= 5 else 1.0
                total_revenue = int(total_revenue * seasonal_factor * weekend_factor)
                
                food_cost_ratio = random.uniform(0.28, 0.35)
                labor_cost_ratio = random.uniform(0.20, 0.28)
                rent_cost_ratio = random.uniform(0.08, 0.12)
                utility_cost_ratio = random.uniform(0.03, 0.06)
                marketing_cost_ratio = random.uniform(0.02, 0.05)
                other_cost_ratio = random.uniform(0.02, 0.05)
                
                food_cost = int(total_revenue * food_cost_ratio)
                labor_cost = int(total_revenue * labor_cost_ratio)
                rent_cost = int(total_revenue * rent_cost_ratio)
                utility_cost = int(total_revenue * utility_cost_ratio)
                marketing_cost = int(total_revenue * marketing_cost_ratio)
                other_cost = int(total_revenue * other_cost_ratio)
                
                total_cost = food_cost + labor_cost + rent_cost + utility_cost + marketing_cost + other_cost
                
                cost_ratio = total_cost / total_revenue if total_revenue > 0 else 0
                gross_margin = (total_revenue - food_cost) / total_revenue if total_revenue > 0 else 0
                net_margin = (total_revenue - total_cost) / total_revenue if total_revenue > 0 else 0
                
                labor_details = {
                    "base_salary": int(labor_cost * 0.7),
                    "bonus": int(labor_cost * 0.15),
                    "social_security": int(labor_cost * 0.1),
                    "other_labor": labor_cost - int(labor_cost * 0.7) - int(labor_cost * 0.15) - int(labor_cost * 0.1)
                }
                
                utility_details = {
                    "electricity": int(utility_cost * 0.5),
                    "water": int(utility_cost * 0.2),
                    "gas": int(utility_cost * 0.25),
                    "other_utility": utility_cost - int(utility_cost * 0.5) - int(utility_cost * 0.2) - int(utility_cost * 0.25)
                }
                
                cost_data.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "store_id": store["store_id"],
                    "store_name": store["store_name"],
                    "store_type": store["store_type"],
                    "total_revenue": total_revenue,
                    "food_cost": food_cost,
                    "food_cost_ratio": round(food_cost_ratio, 4),
                    "labor_cost": labor_cost,
                    "labor_cost_ratio": round(labor_cost_ratio, 4),
                    "rent_cost": rent_cost,
                    "rent_cost_ratio": round(rent_cost_ratio, 4),
                    "utility_cost": utility_cost,
                    "utility_cost_ratio": round(utility_cost_ratio, 4),
                    "marketing_cost": marketing_cost,
                    "marketing_cost_ratio": round(marketing_cost_ratio, 4),
                    "other_cost": other_cost,
                    "other_cost_ratio": round(other_cost_ratio, 4),
                    "total_cost": total_cost,
                    "cost_ratio": round(cost_ratio, 4),
                    "gross_margin": round(gross_margin, 4),
                    "net_margin": round(net_margin, 4),
                    "base_salary_cost": labor_details["base_salary"],
                    "bonus_cost": labor_details["bonus"],
                    "social_security_cost": labor_details["social_security"],
                    "other_labor_cost": labor_details["other_labor"],
                    "electricity_cost": utility_details["electricity"],
                    "water_cost": utility_details["water"],
                    "gas_cost": utility_details["gas"],
                    "other_utility_cost": utility_details["other_utility"]
                })
        
        return pd.DataFrame(cost_data)
    
    def generate_takeout_data(self) -> pd.DataFrame:
        platforms = ["美团", "饿了么", "自配送"]
        takeout_data = []
        order_id = 1
        
        for date in self.date_range:
            for _, store in self.stores.iterrows():
                for platform in platforms:
                    order_count = random.randint(20, 80)
                    
                    for _ in range(order_count):
                        base_order_amount = random.randint(30, 120)
                        
                        platform_fee_ratio = {
                            "美团": 0.18,
                            "饿了么": 0.17,
                            "自配送": 0.05
                        }
                        
                        delivery_fee = random.randint(3, 8)
                        platform_fee = int(base_order_amount * platform_fee_ratio[platform])
                        
                        is_refunded = random.random() < 0.03
                        refund_amount = base_order_amount if is_refunded else 0
                        
                        delivery_duration = random.randint(20, 60)
                        
                        good_review = random.random() < 0.85
                        bad_review = not good_review and random.random() < 0.15
                        
                        peak_hours = [11, 12, 13, 17, 18, 19, 20]
                        order_hour = random.choice(peak_hours) if random.random() < 0.7 else random.randint(10, 21)
                        
                        takeout_data.append({
                            "order_id": f"TO{order_id:08d}",
                            "order_date": date.strftime("%Y-%m-%d"),
                            "order_hour": order_hour,
                            "store_id": store["store_id"],
                            "store_name": store["store_name"],
                            "platform": platform,
                            "order_amount": base_order_amount,
                            "delivery_fee": delivery_fee,
                            "platform_fee": round(platform_fee, 2),
                            "actual_payment": round(base_order_amount + delivery_fee - platform_fee, 2),
                            "refund_amount": refund_amount,
                            "is_refunded": is_refunded,
                            "delivery_duration_minutes": delivery_duration,
                            "is_good_review": good_review,
                            "is_bad_review": bad_review,
                            "review_score": 5 if good_review else (1 if bad_review else random.randint(3, 4)),
                            "dish_count": random.randint(1, 5),
                            "is_peak_hour": order_hour in peak_hours,
                            "distance_km": round(random.uniform(0.5, 5.0), 2)
                        })
                        order_id += 1
        
        return pd.DataFrame(takeout_data)
    
    def generate_employee_data(self) -> pd.DataFrame:
        positions = ["店长", "厨师长", "厨师", "服务员", "收银员", "保洁员"]
        employee_data = []
        employee_id = 1
        
        for _, store in self.stores.iterrows():
            store_employees = {
                "店长": 1,
                "厨师长": 1,
                "厨师": random.randint(3, 6),
                "服务员": random.randint(4, 8),
                "收银员": random.randint(1, 2),
                "保洁员": random.randint(1, 2)
            }
            
            for position, count in store_employees.items():
                for _ in range(count):
                    hire_days_ago = random.randint(90, 1095)
                    hire_date = (datetime.now() - timedelta(days=hire_days_ago))
                    
                    base_salary = {
                        "店长": random.randint(8000, 15000),
                        "厨师长": random.randint(7000, 12000),
                        "厨师": random.randint(4000, 8000),
                        "服务员": random.randint(3000, 5000),
                        "收银员": random.randint(3000, 4500),
                        "保洁员": random.randint(2500, 3500)
                    }
                    
                    work_days = random.randint(24, 28)
                    work_hours = work_days * random.randint(8, 10)
                    
                    sales_contribution = {
                        "店长": random.randint(50000, 150000),
                        "厨师长": random.randint(30000, 80000),
                        "厨师": random.randint(10000, 50000),
                        "服务员": random.randint(5000, 30000),
                        "收银员": random.randint(8000, 25000),
                        "保洁员": random.randint(2000, 8000)
                    }
                    
                    customers_served = random.randint(100, 800)
                    
                    good_review_rate = random.uniform(0.7, 0.98)
                    bad_review_rate = random.uniform(0.01, 0.1)
                    
                    performance_score = random.uniform(60, 100)
                    
                    attendance_status = random.choice(["全勤", "请假1天", "请假2天", "迟到3次"])
                    
                    employee_data.append({
                        "employee_id": f"EMP{employee_id:05d}",
                        "employee_name": f"员工{employee_id}",
                        "position": position,
                        "store_id": store["store_id"],
                        "store_name": store["store_name"],
                        "hire_date": hire_date.strftime("%Y-%m-%d"),
                        "work_years": round(hire_days_ago / 365, 1),
                        "base_salary": base_salary[position],
                        "performance_bonus": int(base_salary[position] * random.uniform(0.1, 0.3)),
                        "total_salary": int(base_salary[position] * (1 + random.uniform(0.1, 0.3))),
                        "work_days": work_days,
                        "work_hours": work_hours,
                        "sales_contribution": sales_contribution[position],
                        "customers_served": customers_served,
                        "good_review_rate": round(good_review_rate, 4),
                        "bad_review_rate": round(bad_review_rate, 4),
                        "performance_score": round(performance_score, 2),
                        "performance_level": "优秀" if performance_score >= 90 else 
                                           "良好" if performance_score >= 80 else 
                                           "合格" if performance_score >= 70 else "待改进",
                        "attendance_status": attendance_status,
                        "is_on_duty": random.random() < 0.95
                    })
                    employee_id += 1
        
        return pd.DataFrame(employee_data)
    
    def generate_alert_data(self) -> pd.DataFrame:
        alert_types = [
            ("库存预警", "库存不足"),
            ("营收预警", "营收低于目标"),
            ("成本预警", "成本超支"),
            ("客流预警", "客流异常下降"),
            ("会员预警", "会员流失预警"),
            ("外卖预警", "外卖差评过多"),
            ("员工预警", "员工绩效异常"),
            ("设备预警", "设备故障预警")
        ]
        
        alert_data = []
        alert_id = 1
        
        for _ in range(50):
            alert_type, alert_content = random.choice(alert_types)
            
            alert_level = random.choice(["高", "中", "低"])
            
            store = self.stores.iloc[random.randint(0, len(self.stores) - 1)]
            
            alert_date = self.start_date + timedelta(days=random.randint(0, self.days - 1))
            
            is_handled = random.random() < 0.6
            handler = f"处理人{random.randint(1, 10)}" if is_handled else None
            handle_date = alert_date + timedelta(hours=random.randint(1, 72)) if is_handled else None
            
            alert_data.append({
                "alert_id": f"ALT{alert_id:06d}",
                "alert_type": alert_type,
                "alert_level": alert_level,
                "store_id": store["store_id"],
                "store_name": store["store_name"],
                "alert_content": alert_content,
                "alert_time": alert_date.strftime("%Y-%m-%d %H:%M:%S"),
                "is_handled": is_handled,
                "handler": handler,
                "handle_time": handle_date.strftime("%Y-%m-%d %H:%M:%S") if handle_date else None,
                "response_hours": round((handle_date - alert_date).total_seconds() / 3600, 1) if is_handled else None
            })
            alert_id += 1
        
        return pd.DataFrame(alert_data)
    
    def generate_all_data(self) -> Dict[str, pd.DataFrame]:
        return {
            "stores": self.stores,
            "revenue": self.generate_revenue_data(),
            "customer_flow": self.generate_customer_flow_data(),
            "dishes": self.generate_dish_data(),
            "members": self.generate_member_data(),
            "inventory": self.generate_inventory_data(),
            "costs": self.generate_cost_data(),
            "takeout": self.generate_takeout_data(),
            "employees": self.generate_employee_data(),
            "alerts": self.generate_alert_data()
        }

if __name__ == "__main__":
    generator = DataGenerator(num_stores=3, days=90)
    data = generator.generate_all_data()
    
    print("数据生成完成！")
    for name, df in data.items():
        print(f"{name}: {len(df)} 条记录")
