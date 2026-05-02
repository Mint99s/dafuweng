#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AI玩家逻辑
实现AI的决策系统
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import random
from config.settings import JAIL_BAIL, MAX_HOUSES, MAX_HOTELS
from core.player import Player
from core.property import Property
from game.board import Board


class AIPlayer(Player):
    """AI玩家类 - 扩展Player类添加AI决策逻辑"""
    
    def __init__(self, player_id, name, color, difficulty='medium'):
        """
        初始化AI玩家
        
        Args:
            player_id: 玩家ID
            name: 玩家名称
            color: 玩家颜色
            difficulty: 难度级别 ('easy', 'medium', 'hard')
        """
        super().__init__(player_id, name, color, is_ai=True)
        self.difficulty = difficulty
        
        # AI个性参数
        if difficulty == 'easy':
            self.risk_tolerance = 0.3  # 低风险偏好
            self.property_value_threshold = 0.6  # 只买高价值地产
            self.build_threshold = 0.8  # 需要更多现金才建造
        elif difficulty == 'hard':
            self.risk_tolerance = 0.7  # 高风险偏好
            self.property_value_threshold = 0.3  # 买更多地产
            self.build_threshold = 0.5  # 更早建造
        else:  # medium
            self.risk_tolerance = 0.5
            self.property_value_threshold = 0.5
            self.build_threshold = 0.65
    
    def decide_buy_property(self, property_obj):
        """
        决定是否购买地产
        
        Args:
            property_obj: 地产对象
            
        Returns:
            bool: 是否购买
        """
        if not self.can_afford(property_obj.price):
            return False
        
        # 计算购买后剩余现金比例
        cash_after = self.money - property_obj.price
        cash_ratio = cash_after / self.money if self.money > 0 else 0
        
        # 检查是否能形成垄断
        can_form_monopoly = self._check_can_form_monopoly(property_obj)
        
        # 基础决策
        base_decision = False
        
        if can_form_monopoly:
            # 如果能形成垄断，更倾向于购买
            base_decision = cash_ratio > (1 - self.risk_tolerance) * 0.3
        else:
            # 评估地产价值
            property_value = self._evaluate_property(property_obj)
            if property_value >= self.property_value_threshold:
                base_decision = cash_ratio > (1 - self.risk_tolerance)
        
        # 添加一些随机性
        final_decision = base_decision and (random.random() < (0.7 + self.risk_tolerance * 0.3))
        
        return final_decision
    
    def _evaluate_property(self, property_obj):
        """
        评估地产价值
        
        Args:
            property_obj: 地产对象
            
        Returns:
            float: 价值评分 (0.0 - 1.0)
        """
        score = 0.5  # 基础分
        
        # 位置因素 - 高流量位置更好
        # 监狱附近、免费停车附近的位置流量更高
        high_traffic_positions = [6, 8, 9, 11, 13, 14, 16, 18, 19, 21, 23, 24, 26, 27, 29]
        if property_obj.tile_index in high_traffic_positions:
            score += 0.2
        
        # 价格因素 - 相对价格
        # 铁路和公共事业通常是好投资
        if property_obj.property_type == 'railroad':
            score += 0.15
        elif property_obj.property_type == 'utility':
            score += 0.1
        
        # 租金回报率
        if property_obj.price > 0:
            rent_ratio = property_obj.rent_values[0] / property_obj.price
            score += rent_ratio * 2  # 放大比例
        
        # 限制在0-1范围内
        return max(0.0, min(1.0, score))
    
    def _check_can_form_monopoly(self, property_obj):
        """
        检查购买这个地产后是否能形成垄断
        
        Args:
            property_obj: 地产对象
            
        Returns:
            bool: 是否能形成垄断
        """
        if not property_obj.group_properties:
            return False
        
        # 统计已拥有的同组地产数量
        owned_in_group = 0
        for prop in property_obj.group_properties:
            if prop.owner == self:
                owned_in_group += 1
        
        # 如果购买这个地产后拥有2个或更多（假设每组2-3个地产）
        total_in_group = len(property_obj.group_properties)
        if owned_in_group + 1 >= total_in_group:
            return True
        
        return False
    
    def decide_build_houses(self, board):
        """
        决定是否建造房屋
        
        Args:
            board: 棋盘对象
            
        Returns:
            list: 要建造的地产列表 [(property_obj, is_hotel), ...]
        """
        build_decisions = []
        
        # 只考虑自己拥有的、已形成垄断的地产
        monopoly_properties = []
        for prop in self.properties:
            if prop.property_type == 'street' and prop.has_monopoly():
                monopoly_properties.append(prop)
        
        if not monopoly_properties:
            return build_decisions
        
        # 检查现金状况
        cash_reserve = self.money * (1 - self.build_threshold)
        
        # 按价值排序，优先在高价值地产建造
        monopoly_properties.sort(key=lambda p: p.rent_values[0], reverse=True)
        
        for prop in monopoly_properties:
            if prop.is_mortgaged:
                continue
            
            # 尝试建造酒店
            if prop.can_build_hotel():
                if self.money >= prop.house_price + cash_reserve:
                    build_decisions.append((prop, True))
                    cash_reserve += prop.house_price  # 增加储备金
                    continue
            
            # 尝试建造房屋
            if prop.can_build_house():
                # 计算需要建造多少才能保持均匀
                # 简化：每次建1个
                if self.money >= prop.house_price + cash_reserve:
                    build_decisions.append((prop, False))
                    cash_reserve += prop.house_price
        
        return build_decisions
    
    def decide_jail_action(self):
        """
        决定在监狱中的行动
        
        Returns:
            str: 行动类型 ('use_card', 'pay_bail', 'roll')
        """
        # 如果有出狱卡，优先使用
        if self.has_get_out_of_jail_free:
            return 'use_card'
        
        # 根据回合数决定
        if self.jail_turns >= 2:
            # 第三回合，如果能支付保释金就支付
            if self.can_afford(JAIL_BAIL):
                return 'pay_bail'
            else:
                return 'roll'
        
        # 检查现金状况和游戏阶段
        cash_ratio = self.money / 15000  # 相对于初始资金
        
        if cash_ratio > 0.5 and self.difficulty == 'easy':
            # 简单AI倾向于支付保释金出狱
            if self.can_afford(JAIL_BAIL):
                return 'pay_bail'
        
        # 默认尝试掷骰子
        return 'roll'
    
    def decide_sell_assets(self, needed_amount):
        """
        决定出售哪些资产
        
        Args:
            needed_amount: 需要的金额
            
        Returns:
            list: 要出售的资产列表 [('house', prop), ('hotel', prop), ('property', prop), ...]
        """
        sell_decisions = []
        current_amount = 0
        
        # 第一步：出售房屋
        # 优先出售低价值地产的房屋
        properties_with_houses = sorted(
            [p for p in self.properties if p.houses > 0 or p.has_hotel],
            key=lambda p: p.rent_values[0]
        )
        
        for prop in properties_with_houses:
            if current_amount >= needed_amount:
                break
            
            # 先出售酒店
            if prop.has_hotel:
                sell_value = prop.house_price // 2
                sell_decisions.append(('hotel', prop))
                current_amount += sell_value
            else:
                # 出售房屋
                while prop.houses > 0 and current_amount < needed_amount:
                    sell_value = prop.house_price // 2
                    sell_decisions.append(('house', prop))
                    current_amount += sell_value
                    prop.houses -= 1  # 临时减少以计算
        
        # 第二步：出售地产
        if current_amount < needed_amount:
            # 优先出售未形成垄断的地产
            properties_to_sell = sorted(
                [p for p in self.properties if p.houses == 0 and not p.has_hotel],
                key=lambda p: 0 if p.has_monopoly() else 1  # 先卖非垄断的
            )
            
            for prop in properties_to_sell:
                if current_amount >= needed_amount:
                    break
                
                sell_value = prop.get_sell_value()
                sell_decisions.append(('property', prop))
                current_amount += sell_value
        
        return sell_decisions
    
    def decide_mortgage_properties(self, needed_amount):
        """
        决定抵押哪些地产
        
        Args:
            needed_amount: 需要的金额
            
        Returns:
            list: 要抵押的地产列表
        """
        mortgage_decisions = []
        current_amount = 0
        
        # 优先抵押未形成垄断的地产
        properties_to_mortgage = sorted(
            [p for p in self.properties if not p.is_mortgaged and p.houses == 0 and not p.has_hotel],
            key=lambda p: 0 if p.has_monopoly() else 1  # 先抵押非垄断的
        )
        
        for prop in properties_to_mortgage:
            if current_amount >= needed_amount:
                break
            
            mortgage_decisions.append(prop)
            current_amount += prop.mortgage_value
        
        return mortgage_decisions
    
    def get_auto_decision(self, game_engine, action_type):
        """
        根据当前游戏状态获取自动决策
        
        Args:
            game_engine: 游戏引擎
            action_type: 动作类型
            
        Returns:
            str: 决策结果
        """
        if action_type == 'buy_property':
            # 获取当前位置的地产
            position = self.position
            tile = game_engine.board.get_tile(position)
            if tile.property_obj:
                if self.decide_buy_property(tile.property_obj):
                    return 'buy_yes'
                else:
                    return 'buy_no'
            return 'buy_no'
        
        elif action_type == 'jail_choice':
            return self.decide_jail_action()
        
        elif action_type == 'build':
            return self.decide_build_houses(game_engine.board)
        
        return None


class SimpleAI:
    """简单AI决策器 - 用于不需要继承Player的场景"""
    
    @staticmethod
    def decide_buy(player, property_obj, difficulty='medium'):
        """
        静态方法：决定是否购买
        
        Args:
            player: 玩家对象
            property_obj: 地产对象
            difficulty: 难度
            
        Returns:
            bool: 是否购买
        """
        if not player.can_afford(property_obj.price):
            return False
        
        # 简单规则：如果价格小于当前现金的50%就买
        cash_ratio = property_obj.price / player.money
        
        if difficulty == 'easy':
            threshold = 0.3
        elif difficulty == 'hard':
            threshold = 0.7
        else:
            threshold = 0.5
        
        # 铁路和公共事业总是好投资
        if property_obj.property_type in ['railroad', 'utility']:
            threshold *= 1.5
        
        return cash_ratio < threshold and random.random() < 0.8
    
    @staticmethod
    def decide_jail(player):
        """
        决定监狱行动
        
        Args:
            player: 玩家对象
            
        Returns:
            str: 行动类型
        """
        if player.has_get_out_of_jail_free:
            return 'use_jail_card'
        
        if player.jail_turns >= 2:
            if player.can_afford(JAIL_BAIL):
                return 'pay_bail'
        
        return 'roll_jail'
    
    @staticmethod
    def decide_sell_for_cash(player, needed):
        """
        决定出售资产获取现金
        
        Args:
            player: 玩家对象
            needed: 需要的金额
            
        Returns:
            tuple: (卖出房屋数量, 卖出酒店数量, 抵押地产数量)
        """
        houses_sold = 0
        hotels_sold = 0
        mortgages = 0
        
        # 先卖房屋
        for prop in player.properties:
            if prop.houses > 0 and player.money < needed:
                while prop.houses > 0 and player.money < needed:
                    prop.sell_house(player)
                    houses_sold += 1
            
            if prop.has_hotel and player.money < needed:
                prop.sell_hotel(player)
                hotels_sold += 1
        
        # 再抵押地产
        if player.money < needed:
            for prop in player.properties:
                if not prop.is_mortgaged and prop.houses == 0 and not prop.has_hotel:
                    if player.money < needed:
                        prop.mortgage(player)
                        mortgages += 1
        
        return houses_sold, hotels_sold, mortgages
