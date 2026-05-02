#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
游戏引擎
负责管理游戏流程、回合管理、事件处理
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
import random
from config.settings import (
    INITIAL_MONEY, START_BONUS, JAIL_TILE, JAIL_BAIL, MAX_JAIL_TURNS,
    GAME_STATE_MENU, GAME_STATE_PLAYING, GAME_STATE_ROLLING,
    GAME_STATE_MOVING, GAME_STATE_ACTION, GAME_STATE_GAME_OVER,
    EVENT_DICE_ROLLED, EVENT_PLAYER_MOVED, EVENT_PROPERTY_BOUGHT,
    EVENT_RENT_PAID, EVENT_CARD_DRAWN, EVENT_PLAYER_JAILED,
    EVENT_PLAYER_RELEASED, EVENT_PLAYER_BANKRUPT, EVENT_TURN_END,
    EVENT_GAME_OVER
)
from core.player import Player
from core.card import create_card_decks
from game.board import Board
from game.dice import Dice, AnimatedDice
from game.event_system import EventManager, trigger_event, get_event_manager


class GameEngine:
    """游戏引擎类"""
    
    def __init__(self):
        """初始化游戏引擎"""
        self.board = Board()
        self.dice = AnimatedDice()
        self.chance_deck, self.community_deck = create_card_decks()
        self.event_manager = get_event_manager()
        
        # 游戏状态
        self.players = []
        self.current_player_index = 0
        self.turn_number = 0
        self.game_state = GAME_STATE_MENU
        
        # 当前回合状态
        self.current_action = None
        self.current_card = None
        self.waiting_for_input = False
        self.action_message = ""
        
        # 移动动画
        self.is_animating = False
        self.animation_target = 0
        self.animation_start = 0
        self.animation_progress = 0.0
        self.animation_speed = 0.1
    
    def initialize_game(self, player_names, ai_count=0):
        """
        初始化游戏
        
        Args:
            player_names: 玩家名称列表
            ai_count: AI玩家数量
        """
        # 清空玩家列表
        self.players = []
        
        # 创建人类玩家
        for i, name in enumerate(player_names):
            from config.settings import PLAYER_COLORS
            player = Player(
                player_id=i,
                name=name,
                color=PLAYER_COLORS[i % len(PLAYER_COLORS)],
                is_ai=False
            )
            self.players.append(player)
        
        # 创建AI玩家
        total_players = len(player_names)
        for i in range(ai_count):
            from config.settings import PLAYER_COLORS
            ai_index = (total_players + i) % len(PLAYER_COLORS)
            ai_player = Player(
                player_id=total_players + i,
                name=f"电脑玩家{i+1}",
                color=PLAYER_COLORS[ai_index],
                is_ai=True
            )
            self.players.append(ai_player)
        
        # 重置游戏状态
        self.current_player_index = 0
        self.turn_number = 0
        self.game_state = GAME_STATE_PLAYING
        
        # 重置卡牌堆
        self.chance_deck, self.community_deck = create_card_decks()
        
        print(f"游戏初始化完成！共 {len(self.players)} 名玩家")
        for player in self.players:
            print(f"  - {player.name} ({'AI' if player.is_ai else '人类'})")
    
    def get_current_player(self):
        """
        获取当前玩家
        
        Returns:
            Player: 当前玩家对象
        """
        if self.players:
            return self.players[self.current_player_index]
        return None
    
    def start_turn(self):
        """开始当前玩家的回合"""
        self.turn_number += 1
        current_player = self.get_current_player()
        
        print(f"\n=== 第 {self.turn_number} 回合 - {current_player.name} 的回合 ===")
        
        # 重置双骰计数
        current_player.doubles_count = 0
        
        # 检查是否在监狱
        if current_player.in_jail:
            self._handle_jail_turn()
        else:
            self.game_state = GAME_STATE_ROLLING
            self.action_message = f"{current_player.name}，请掷骰子！"
    
    def _handle_jail_turn(self):
        """处理监狱中的回合"""
        current_player = self.get_current_player()
        
        # 如果有出狱卡，可以使用
        if current_player.has_get_out_of_jail_free:
            self.current_action = "jail_choice"
            self.action_message = f"{current_player.name}，你有出狱卡！是否使用？"
            self.waiting_for_input = True
        else:
            # 尝试掷双骰出狱
            self.game_state = GAME_STATE_ROLLING
            self.action_message = f"{current_player.name}，掷骰子尝试出狱（掷出双骰即可出狱）"
    
    def roll_dice(self):
        """
        掷骰子
        
        Returns:
            tuple: (value1, value2, is_double)
        """
        current_player = self.get_current_player()
        
        # 开始动画
        self.dice.roll_with_animation()
        self.is_animating = True
        
        value1, value2, is_double = self.dice.value1, self.dice.value2, self.dice.is_double
        
        # 触发事件
        trigger_event(EVENT_DICE_ROLLED, {
            'player': current_player,
            'dice1': value1,
            'dice2': value2,
            'is_double': is_double,
            'total': value1 + value2
        })
        
        return value1, value2, is_double
    
    def process_dice_roll(self, value1, value2, is_double):
        """
        处理掷骰子结果
        
        Args:
            value1: 第一个骰子值
            value2: 第二个骰子值
            is_double: 是否双骰
        """
        current_player = self.get_current_player()
        total = value1 + value2
        
        # 处理监狱情况
        if current_player.in_jail:
            if is_double:
                # 掷出双骰，出狱
                current_player.try_leave_jail(rolled_doubles=True)
                trigger_event(EVENT_PLAYER_RELEASED, {
                    'player': current_player,
                    'method': '掷出双骰'
                })
                # 移动
                self._move_player(total)
            else:
                # 没有掷出双骰
                current_player.try_leave_jail()
                
                if current_player.in_jail:
                    # 仍然在监狱
                    self.end_turn()
                else:
                    # 出狱了（支付保释金
                    trigger_event(EVENT_PLAYER_RELEASED, {
                        'player': current_player,
                        'method': '支付保释金'
                    })
                    self._move_player(total)
        else:
            # 正常移动
            if is_double:
                current_player.doubles_count += 1
                current_player.just_rolled_doubles = True
                
                # 连续三次双骰，进入监狱
                if current_player.doubles_count >= 3:
                    current_player.go_to_jail()
                    trigger_event(EVENT_PLAYER_JAILED, {
                        'player': current_player,
                        'reason': '连续三次掷出双骰'
                    })
                    self.end_turn()
                else:
                    self._move_player(total)
            else:
                current_player.just_rolled_doubles = False
                self._move_player(total)
    
    def _move_player(self, steps):
        """
        移动玩家
        
        Args:
            steps: 移动步数
        """
        current_player = self.get_current_player()
        old_position = current_player.position
        
        # 计算新位置
        passed_go = current_player.move_forward(steps)
        new_position = current_player.position
        
        # 触发事件
        trigger_event(EVENT_PLAYER_MOVED, {
            'player': current_player,
            'from': old_position,
            'to': new_position,
            'steps': steps,
            'passed_go': passed_go
        })
        
        if passed_go:
            print(f"{current_player.name} 经过起点，获得 {START_BONUS} 金币！")
        
        # 设置移动动画
        self.is_animating = True
        self.animation_start = old_position
        self.animation_target = new_position
        self.animation_progress = 0.0
        
        self.game_state = GAME_STATE_MOVING
    
    def handle_landing(self):
        """处理玩家落地"""
        current_player = self.get_current_player()
        position = current_player.position
        tile = self.board.get_tile(position)
        
        print(f"{current_player.name} 落在了 {tile.name}（位置 {position}）")
        
        # 根据格子类型处理
        if tile.tile_type == 'go':
            # 起点（已经在移动时处理过了）
            self._check_doubles_continue()
        
        elif tile.tile_type == 'property':
            self._handle_property_landing(tile)
        
        elif tile.tile_type == 'railroad':
            self._handle_property_landing(tile)
        
        elif tile.tile_type == 'utility':
            self._handle_utility_landing(tile)
        
        elif tile.tile_type == 'chance':
            self._draw_chance_card()
        
        elif tile.tile_type == 'community':
            self._draw_community_card()
        
        elif tile.tile_type == 'tax':
            self._handle_tax(tile)
        
        elif tile.tile_type == 'go_to_jail':
            self._send_to_jail()
        
        elif tile.tile_type == 'jail':
            # 仅访问，不处理
            self._check_doubles_continue()
        
        elif tile.tile_type == 'free_parking':
            # 免费停车，不处理
            self._check_doubles_continue()
        
        else:
            self._check_doubles_continue()
    
    def _handle_property_landing(self, tile):
        """
        处理落在地产上
        
        Args:
            tile: Tile对象
        """
        current_player = self.get_current_player()
        prop = tile.property_obj
        
        if prop.owner is None:
            # 地产未被购买
            if current_player.can_afford(prop.price):
                self.current_action = "buy_property"
                self.game_state = GAME_STATE_ACTION
                self.action_message = f"{current_player.name}，是否购买 {prop.name}？价格：{prop.price} 金币"
                self.waiting_for_input = True
            else:
                print(f"{current_player.name} 资金不足，无法购买 {prop.name}")
                self._check_doubles_continue()
        
        elif prop.owner != current_player and not prop.is_mortgaged:
            # 支付租金
            rent = prop.get_rent()
            
            if current_player.can_afford(rent):
                current_player.pay(rent, prop.owner)
                trigger_event(EVENT_RENT_PAID, {
                    'payer': current_player,
                    'recipient': prop.owner,
                    'property': prop,
                    'amount': rent
                })
                print(f"{current_player.name} 向 {prop.owner.name} 支付了 {rent} 金币的租金")
            else:
                # 资金不足，可能破产
                self._handle_bankruptcy(current_player, prop.owner, rent)
        
        else:
            # 自己的地产或已抵押
            self._check_doubles_continue()
    
    def _handle_utility_landing(self, tile):
        """
        处理落在公共事业上
        
        Args:
            tile: Tile对象
        """
        current_player = self.get_current_player()
        prop = tile.property_obj
        
        if prop.owner is None:
            # 未被购买
            if current_player.can_afford(prop.price):
                self.current_action = "buy_property"
                self.game_state = GAME_STATE_ACTION
                self.action_message = f"{current_player.name}，是否购买 {prop.name}？价格：{prop.price} 金币"
                self.waiting_for_input = True
            else:
                self._check_doubles_continue()
        
        elif prop.owner != current_player:
            # 支付租金（基于骰子值）
            dice_total = self.dice.get_total()
            rent = prop.get_rent(dice_total)
            
            if current_player.can_afford(rent):
                current_player.pay(rent, prop.owner)
                trigger_event(EVENT_RENT_PAID, {
                    'payer': current_player,
                    'recipient': prop.owner,
                    'property': prop,
                    'amount': rent
                })
                print(f"{current_player.name} 向 {prop.owner.name} 支付了 {rent} 金币的租金（骰子值：{dice_total}）")
            else:
                self._handle_bankruptcy(current_player, prop.owner, rent)
        
        else:
            self._check_doubles_continue()
    
    def _handle_tax(self, tile):
        """
        处理税收
        
        Args:
            tile: Tile对象
        """
        current_player = self.get_current_player()
        
        if "所得" in tile.name:
            # 所得税：2000或10%
            tax1 = 2000
            tax2 = int(current_player.get_net_worth() // 10)
            tax = min(tax1, tax2)
        else:
            # 奢侈税：1000
            tax = 1000
        
        if current_player.can_afford(tax):
            current_player.pay(tax)
            print(f"{current_player.name} 支付了 {tax} 金币的税金")
        else:
            self._handle_bankruptcy(current_player, None, tax)
        
        self._check_doubles_continue()
    
    def _send_to_jail(self):
        """将玩家送入监狱"""
        current_player = self.get_current_player()
        current_player.go_to_jail()
        
        trigger_event(EVENT_PLAYER_JAILED, {
            'player': current_player,
            'reason': '落在进入监狱格子'
        })
        
        print(f"{current_player.name} 进入了监狱！")
        self.end_turn()
    
    def _draw_chance_card(self):
        """抽取机会卡"""
        current_player = self.get_current_player()
        card = self.chance_deck.draw()
        
        self.current_card = card
        
        trigger_event(EVENT_CARD_DRAWN, {
            'player': current_player,
            'card': card,
            'deck': 'chance'
        })
        
        print(f"{current_player.name} 抽到了机会卡：{card.title}")
        print(f"  描述：{card.description}")
        
        # 应用卡牌效果
        result = card.apply(current_player, self)
        
        if result.get('success'):
            print(f"  结果：{result.get('message')}")
        
        # 检查是否需要处理移动后的处理
        if "前进" in card.title or "后退" in card.title:
            # 移动到新位置后需要处理落地
            self.game_state = GAME_STATE_MOVING
            self.is_animating = True
            self.animation_start = self.animation_target  # 使用当前位置作为起点
            self.animation_target = current_player.position
            self.animation_progress = 0.0
        else:
            self._check_doubles_continue()
    
    def _draw_community_card(self):
        """抽取命运卡"""
        current_player = self.get_current_player()
        card = self.community_deck.draw()
        
        self.current_card = card
        
        trigger_event(EVENT_CARD_DRAWN, {
            'player': current_player,
            'card': card,
            'deck': 'community'
        })
        
        print(f"{current_player.name} 抽到了命运卡：{card.title}")
        print(f"  描述：{card.description}")
        
        # 应用卡牌效果
        result = card.apply(current_player, self)
        
        if result.get('success'):
            print(f"  结果：{result.get('message')}")
        
        # 检查是否需要处理移动后的处理
        if "前进" in card.title or "进入监狱" in card.title:
            if "进入监狱" in card.title:
                self.end_turn()
            else:
                self.game_state = GAME_STATE_MOVING
                self.is_animating = True
                self.animation_start = self.animation_target
                self.animation_target = current_player.position
                self.animation_progress = 0.0
        else:
            self._check_doubles_continue()
    
    def buy_current_property(self):
        """购买当前位置的地产"""
        current_player = self.get_current_player()
        position = current_player.position
        tile = self.board.get_tile(position)
        prop = tile.property_obj
        
        if prop and prop.owner is None:
            if current_player.buy_property(prop):
                trigger_event(EVENT_PROPERTY_BOUGHT, {
                    'player': current_player,
                    'property': prop,
                    'price': prop.price
                })
                print(f"{current_player.name} 购买了 {prop.name}，支付了 {prop.price} 金币")
                return True
            else:
                print(f"{current_player.name} 无法购买 {prop.name}")
                return False
        return False
    
    def _check_doubles_continue(self):
        """检查是否因为双骰继续回合"""
        current_player = self.get_current_player()
        
        if current_player.just_rolled_doubles and not current_player.in_jail:
            print(f"{current_player.name} 掷出了双骰，可以再掷一次！")
            self.game_state = GAME_STATE_ROLLING
            self.action_message = f"{current_player.name}，掷出了双骰！请再掷一次骰子！"
        else:
            self.end_turn()
    
    def end_turn(self):
        """结束当前回合"""
        current_player = self.get_current_player()
        
        trigger_event(EVENT_TURN_END, {
            'player': current_player,
            'turn_number': self.turn_number
        })
        
        print(f"{current_player.name} 的回合结束")
        
        # 检查破产
        if current_player.money < 0 and not self._try_sell_assets(current_player):
            self._handle_bankruptcy(current_player, None, 0)
        
        # 检查游戏是否结束
        if self._check_game_over():
            return
        
        # 切换到下一个玩家
        self._next_player()
    
    def _next_player(self):
        """切换到下一个玩家"""
        # 找到下一个未破产的玩家
        for _ in range(len(self.players)):
            self.current_player_index = (self.current_player_index + 1) % len(self.players)
            if not self.players[self.current_player_index].is_bankrupt:
                break
        
        # 开始新回合
        self.start_turn()
    
    def _try_sell_assets(self, player):
        """
        尝试出售资产以避免破产
        
        Args:
            player: 玩家对象
            
        Returns:
            bool: 是否成功获得足够资金
        """
        if player.money >= 0:
            return True
        
        # 简单实现：AI自动出售资产
        needed = -player.money + 100  # 多卖一点确保够用
        
        # 先出售房屋
        for prop in player.get_properties_with_houses():
            while prop.houses > 0 and player.money < needed:
                if prop.sell_house(player):
                    print(f"{player.name} 出售了 {prop.name} 的房屋")
            
            while prop.has_hotel and player.money < needed:
                if prop.sell_hotel(player):
                    print(f"{player.name} 出售了 {prop.name} 的酒店")
        
        # 再出售地产
        for prop in player.get_sellable_properties():
            if player.money >= needed:
                break
            if prop.sell_property(player):
                print(f"{player.name} 抵押出售了 {prop.name}")
        
        return player.money >= 0
    
    def _handle_bankruptcy(self, player, creditor, amount):
        """
        处理破产
        
        Args:
            player: 破产的玩家
            creditor: 债权人（玩家或None表示银行）
            amount: 欠款金额
        """
        player.is_bankrupt = True
        
        trigger_event(EVENT_PLAYER_BANKRUPT, {
            'player': player,
            'creditor': creditor,
            'amount': amount
        })
        
        print(f"\n*** {player.name} 破产了！ ***")
        
        # 将所有资产转移给债权人
        for prop in player.properties[:]:
            # 先出售所有房屋
            while prop.houses > 0:
                prop.sell_house(player)
            while prop.has_hotel:
                prop.sell_hotel(player)
            
            # 转移地产所有权
            if creditor and isinstance(creditor, Player):
                prop.owner = creditor
                creditor.properties.append(prop)
            else:
                prop.owner = None
            
            player.properties.remove(prop)
        
        # 检查游戏是否结束
        self._check_game_over()
        
        if not self._is_game_over():
            self.end_turn()
    
    def _check_game_over(self):
        """
        检查游戏是否结束
        
        Returns:
            bool: 游戏是否结束
        """
        if self._is_game_over():
            self._end_game()
            return True
        return False
    
    def _is_game_over(self):
        """
        检查游戏是否结束（内部方法）
        
        Returns:
            bool: 游戏是否结束
        """
        active_players = [p for p in self.players if not p.is_bankrupt]
        return len(active_players) <= 1
    
    def _end_game(self):
        """结束游戏"""
        self.game_state = GAME_STATE_GAME_OVER
        
        # 找到获胜者
        winner = None
        max_net_worth = -1
        
        for player in self.players:
            if not player.is_bankrupt:
                net_worth = player.get_net_worth()
                if net_worth > max_net_worth:
                    max_net_worth = net_worth
                    winner = player
        
        trigger_event(EVENT_GAME_OVER, {
            'winner': winner,
            'net_worth': max_net_worth
        })
        
        print("\n" + "="*50)
        print("游戏结束！")
        print(f"获胜者：{winner.name}")
        print(f"净资产：{max_net_worth} 金币")
        print("="*50)
    
    def get_winner(self):
        """
        获取获胜者
        
        Returns:
            Player: 获胜者玩家对象
        """
        if self.game_state != GAME_STATE_GAME_OVER:
            return None
        
        for player in self.players:
            if not player.is_bankrupt:
                return player
        return None
    
    def update_animation(self):
        """
        更新动画状态
        
        Returns:
            bool: 动画是否结束
        """
        if not self.is_animating:
            return True
        
        # 更新骰子动画
        if self.game_state == GAME_STATE_ROLLING:
            if self.dice.update_animation():
                # 骰子动画结束
                self.is_animating = False
                
                # 处理骰子结果
                value1, value2, is_double = self.dice.value1, self.dice.value2, self.dice.is_double
                self.process_dice_roll(value1, value2, is_double)
                return True
        
        # 更新移动动画
        elif self.game_state == GAME_STATE_MOVING:
            self.animation_progress += self.animation_speed
            
            if self.animation_progress >= 1.0:
                self.animation_progress = 1.0
                self.is_animating = False
                
                # 处理落地
                self.handle_landing()
                return True
        
        return False
    
    def handle_action(self, action_type, **kwargs):
        """
        处理玩家动作
        
        Args:
            action_type: 动作类型
            **kwargs: 额外参数
        """
        current_player = self.get_current_player()
        
        if action_type == "buy_yes":
            if self.buy_current_property():
                self.waiting_for_input = False
                self._check_doubles_continue()
        
        elif action_type == "buy_no":
            self.waiting_for_input = False
            print(f"{current_player.name} 选择不购买")
            self._check_doubles_continue()
        
        elif action_type == "use_jail_card":
            if current_player.has_get_out_of_jail_free:
                current_player.try_leave_jail(use_card=True)
                trigger_event(EVENT_PLAYER_RELEASED, {
                    'player': current_player,
                    'method': '使用出狱卡'
                })
                self.waiting_for_input = False
                self.game_state = GAME_STATE_ROLLING
        
        elif action_type == "pay_bail":
            if current_player.can_afford(JAIL_BAIL):
                current_player.try_leave_jail(pay_bail=True)
                trigger_event(EVENT_PLAYER_RELEASED, {
                    'player': current_player,
                    'method': '支付保释金'
                })
                self.waiting_for_input = False
                self.game_state = GAME_STATE_ROLLING
        
        elif action_type == "roll_jail":
            self.waiting_for_input = False
            self.game_state = GAME_STATE_ROLLING
