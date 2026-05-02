#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
卡牌类（机会卡和命运卡）
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import random
from config.settings import JAIL_TILE


class Card:
    """卡牌基类"""
    
    def __init__(self, card_id, card_type, title, description, effect_function):
        """
        初始化卡牌
        
        Args:
            card_id: 卡牌ID
            card_type: 卡牌类型 ('chance' 或 'community')
            title: 卡牌标题
            description: 卡牌描述
            effect_function: 效果函数（接受player和game参数）
        """
        self.card_id = card_id
        self.card_type = card_type
        self.title = title
        self.description = description
        self.effect_function = effect_function
    
    def apply(self, player, game):
        """
        应用卡牌效果
        
        Args:
            player: 抽到卡牌的玩家
            game: 游戏实例
            
        Returns:
            dict: 效果结果 {'success': bool, 'message': str}
        """
        return self.effect_function(player, game)
    
    def __str__(self):
        """字符串表示"""
        type_str = "机会卡" if self.card_type == 'chance' else "命运卡"
        return f"{type_str}: {self.title}"
    
    def __repr__(self):
        """表示"""
        return self.__str__()


class CardDeck:
    """卡牌堆类"""
    
    def __init__(self, card_type):
        """
        初始化卡牌堆
        
        Args:
            card_type: 卡牌类型 ('chance' 或 'community')
        """
        self.card_type = card_type
        self.cards = []
        self.discards = []
        self.current_index = 0
    
    def add_card(self, card):
        """
        添加卡牌到牌堆
        
        Args:
            card: Card对象
        """
        self.cards.append(card)
    
    def shuffle(self):
        """洗牌"""
        random.shuffle(self.cards)
        self.current_index = 0
    
    def draw(self):
        """
        抽一张卡牌
        
        Returns:
            Card: 抽到的卡牌
        """
        if self.current_index >= len(self.cards):
            # 牌堆用完了，重新洗牌
            self.shuffle()
        
        card = self.cards[self.current_index]
        self.current_index += 1
        
        # 如果是需要放回的卡牌（除了出狱卡），放入弃牌堆
        # 出狱卡会被玩家持有，使用后才放回
        if "出狱" not in card.title:
            self.discards.append(card)
        
        return card
    
    def return_card(self, card):
        """
        将卡牌放回弃牌堆
        
        Args:
            card: Card对象
        """
        self.discards.append(card)


# 卡牌效果函数
def effect_advance_to_go(player, game):
    """前进到起点"""
    player.position = 0
    player.receive(2000)
    return {'success': True, 'message': '前进到起点，获得2000金币！'}


def effect_go_to_jail(player, game):
    """进入监狱"""
    player.go_to_jail()
    return {'success': True, 'message': '进入监狱！'}


def effect_bank_dividend(player, game):
    """银行红利"""
    player.receive(500)
    return {'success': True, 'message': '银行红利：获得500金币！'}


def effect_doctors_fee(player, game):
    """医生费用"""
    if player.pay(100):
        return {'success': True, 'message': '医生费用：支付100金币！'}
    return {'success': False, 'message': '资金不足！'}


def effect_get_out_of_jail_free(player, game):
    """出狱免费卡"""
    player.has_get_out_of_jail_free = True
    return {'success': True, 'message': '获得出狱免费卡！', 'keep_card': True}


def effect_go_back_3_spaces(player, game):
    """后退3格"""
    player.position = (player.position - 3) % 40
    return {'success': True, 'message': '后退3格！'}


def effect_go_to_railroad(player, game):
    """前进到最近的铁路"""
    # 铁路位置：5, 15, 25, 35
    railroads = [5, 15, 25, 35]
    current_pos = player.position
    
    # 找下一个铁路
    for railroad in railroads:
        if railroad > current_pos:
            # 检查是否经过起点
            passed_go = False
            if railroad < current_pos:
                player.receive(2000)
                passed_go = True
            
            player.position = railroad
            msg = f"前进到铁路（位置{railroad}）！"
            if passed_go:
                msg += " 经过起点获得2000金币！"
            return {'success': True, 'message': msg}
    
    # 如果没有找到，去第一个铁路（经过起点）
    player.receive(2000)
    player.position = railroads[0]
    return {'success': True, 'message': f'前进到铁路（位置{railroads[0]}）！经过起点获得2000金币！'}


def effect_go_to_utility(player, game):
    """前进到最近的公共事业"""
    # 公共事业位置：12, 28
    utilities = [12, 28]
    current_pos = player.position
    
    for utility in utilities:
        if utility > current_pos:
            passed_go = False
            if utility < current_pos:
                player.receive(2000)
                passed_go = True
            
            player.position = utility
            msg = f"前进到公共事业（位置{utility}）！"
            if passed_go:
                msg += " 经过起点获得2000金币！"
            return {'success': True, 'message': msg}
    
    player.receive(2000)
    player.position = utilities[0]
    return {'success': True, 'message': f'前进到公共事业（位置{utilities[0]}）！经过起点获得2000金币！'}


def effect_speeding_fine(player, game):
    """超速罚款"""
    if player.pay(200):
        return {'success': True, 'message': '超速罚款：支付200金币！'}
    return {'success': False, 'message': '资金不足！'}


def effect_repair_properties(player, game):
    """房屋维修"""
    # 计算需要支付的维修费
    house_count = 0
    hotel_count = 0
    
    for prop in player.properties:
        if prop.property_type == 'street':
            if prop.has_hotel:
                hotel_count += 1
            else:
                house_count += prop.houses
    
    cost = house_count * 100 + hotel_count * 500
    
    if player.pay(cost):
        return {'success': True, 'message': f'房屋维修：支付{cost}金币（{house_count}栋房屋，{hotel_count}栋酒店）！'}
    return {'success': False, 'message': f'资金不足！需要支付{cost}金币！'}


def effect_poor_tax(player, game):
    """穷人税"""
    if player.pay(100):
        return {'success': True, 'message': '穷人税：支付100金币！'}
    return {'success': False, 'message': '资金不足！'}


def effect_student_grant(player, game):
    """助学金"""
    player.receive(200)
    return {'success': True, 'message': '助学金：获得200金币！'}


def effect_life_insurance(player, game):
    """人寿保险到期"""
    player.receive(1000)
    return {'success': True, 'message': '人寿保险到期：获得1000金币！'}


def effect_hospital_fee(player, game):
    """住院费用"""
    if player.pay(100):
        return {'success': True, 'message': '住院费用：支付100金币！'}
    return {'success': False, 'message': '资金不足！'}


def effect_school_fee(player, game):
    """学费"""
    if player.pay(150):
        return {'success': True, 'message': '学费：支付150金币！'}
    return {'success': False, 'message': '资金不足！'}


def effect_beauty_contest(player, game):
    """选美比赛"""
    player.receive(200)
    return {'success': True, 'message': '选美比赛获奖：获得200金币！'}


def effect_inherit_money(player, game):
    """继承遗产"""
    player.receive(1000)
    return {'success': True, 'message': '继承遗产：获得1000金币！'}


def effect_stock_sale(player, game):
    """股票出售"""
    player.receive(500)
    return {'success': True, 'message': '股票出售：获得500金币！'}


def effect_birthday(player, game):
    """生日：从其他玩家获得金币"""
    total_gift = 0
    for other_player in game.players:
        if other_player != player and not other_player.is_bankrupt:
            if other_player.can_afford(200):
                other_player.pay(200, player)
                total_gift += 200
    
    return {'success': True, 'message': f'生日：从其他玩家获得{total_gift}金币！'}


def effect_consultancy_fee(player, game):
    """咨询费"""
    player.receive(500)
    return {'success': True, 'message': '咨询费：获得500金币！'}


def effect_street_repair(player, game):
    """街道维修"""
    house_count = 0
    hotel_count = 0
    
    for prop in player.properties:
        if prop.property_type == 'street':
            if prop.has_hotel:
                hotel_count += 1
            else:
                house_count += prop.houses
    
    cost = house_count * 80 + hotel_count * 400
    
    if player.pay(cost):
        return {'success': True, 'message': f'街道维修：支付{cost}金币！'}
    return {'success': False, 'message': f'资金不足！需要支付{cost}金币！'}


def effect_bank_error(player, game):
    """银行错误"""
    player.receive(2000)
    return {'success': True, 'message': '银行错误：获得2000金币！'}


def effect_income_tax_refund(player, game):
    """所得税退税"""
    player.receive(200)
    return {'success': True, 'message': '所得税退税：获得200金币！'}


def effect_building_loan(player, game):
    """建筑贷款到期"""
    if player.pay(300):
        return {'success': True, 'message': '建筑贷款到期：支付300金币！'}
    return {'success': False, 'message': '资金不足！'}


# 创建预设卡牌
def create_chance_cards():
    """创建机会卡"""
    cards = [
        Card(1, 'chance', '前进到起点', '前进到起点，经过起点可获得2000金币', effect_advance_to_go),
        Card(2, 'chance', '进入监狱', '直接进入监狱，不经过起点', effect_go_to_jail),
        Card(3, 'chance', '银行红利', '银行支付你500金币红利', effect_bank_dividend),
        Card(4, 'chance', '出狱免费卡', '这张卡可以让你免费出狱一次', effect_get_out_of_jail_free),
        Card(5, 'chance', '后退3格', '向后移动3格', effect_go_back_3_spaces),
        Card(6, 'chance', '前进到铁路', '前进到最近的铁路', effect_go_to_railroad),
        Card(7, 'chance', '超速罚款', '超速罚款200金币', effect_speeding_fine),
        Card(8, 'chance', '房屋维修', '按房屋数量支付维修费', effect_repair_properties),
        Card(9, 'chance', '前进到铁路', '前进到最近的铁路', effect_go_to_railroad),
        Card(10, 'chance', '前进到公共事业', '前进到最近的公共事业', effect_go_to_utility),
    ]
    return cards


def create_community_cards():
    """创建命运卡"""
    cards = [
        Card(101, 'community', '前进到起点', '前进到起点，获得2000金币', effect_advance_to_go),
        Card(102, 'community', '银行错误', '银行错误，多给了你2000金币', effect_bank_error),
        Card(103, 'community', '医生费用', '支付医生费用100金币', effect_doctors_fee),
        Card(104, 'community', '人寿保险', '人寿保险到期，获得1000金币', effect_life_insurance),
        Card(105, 'community', '进入监狱', '直接进入监狱', effect_go_to_jail),
        Card(106, 'community', '出狱免费卡', '这张卡可以让你免费出狱一次', effect_get_out_of_jail_free),
        Card(107, 'community', '穷人税', '支付穷人税100金币', effect_poor_tax),
        Card(108, 'community', '助学金', '获得助学金200金币', effect_student_grant),
        Card(109, 'community', '住院费用', '支付住院费用100金币', effect_hospital_fee),
        Card(110, 'community', '学费', '支付学费150金币', effect_school_fee),
        Card(111, 'community', '选美比赛', '选美比赛获奖，获得200金币', effect_beauty_contest),
        Card(112, 'community', '继承遗产', '继承遗产，获得1000金币', effect_inherit_money),
        Card(113, 'community', '股票出售', '出售股票，获得500金币', effect_stock_sale),
        Card(114, 'community', '生日', '每位玩家给你200金币作为生日礼物', effect_birthday),
        Card(115, 'community', '咨询费', '获得咨询费500金币', effect_consultancy_fee),
        Card(116, 'community', '街道维修', '支付街道维修费', effect_street_repair),
        Card(117, 'community', '所得税退税', '获得所得税退税200金币', effect_income_tax_refund),
        Card(118, 'community', '建筑贷款', '建筑贷款到期，支付300金币', effect_building_loan),
    ]
    return cards


def create_card_decks():
    """
    创建并初始化卡牌堆
    
    Returns:
        tuple: (chance_deck, community_deck)
    """
    # 创建机会卡堆
    chance_deck = CardDeck('chance')
    for card in create_chance_cards():
        chance_deck.add_card(card)
    chance_deck.shuffle()
    
    # 创建命运卡堆
    community_deck = CardDeck('community')
    for card in create_community_cards():
        community_deck.add_card(card)
    community_deck.shuffle()
    
    return chance_deck, community_deck
