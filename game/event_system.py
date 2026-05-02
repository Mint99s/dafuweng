#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
事件系统
用于处理游戏中的各种事件通知
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    EVENT_DICE_ROLLED, EVENT_PLAYER_MOVED, EVENT_PROPERTY_BOUGHT,
    EVENT_RENT_PAID, EVENT_CARD_DRAWN, EVENT_PLAYER_JAILED,
    EVENT_PLAYER_RELEASED, EVENT_PLAYER_BANKRUPT, EVENT_TURN_END,
    EVENT_GAME_OVER
)


class Event:
    """事件类"""
    
    def __init__(self, event_type, data=None):
        """
        初始化事件
        
        Args:
            event_type: 事件类型（字符串）
            data: 事件相关数据（字典）
        """
        self.event_type = event_type
        self.data = data or {}
        self.handled = False
    
    def __str__(self):
        """字符串表示"""
        return f"Event({self.event_type}, {self.data})"
    
    def __repr__(self):
        """表示"""
        return self.__str__()


class EventListener:
    """事件监听器基类"""
    
    def __init__(self, name):
        """
        初始化监听器
        
        Args:
            name: 监听器名称
        """
        self.name = name
    
    def handle_event(self, event):
        """
        处理事件
        
        Args:
            event: Event对象
            
        Returns:
            bool: 是否处理了事件
        """
        raise NotImplementedError("Subclasses must implement handle_event method")


class EventManager:
    """事件管理器"""
    
    _instance = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """初始化事件管理器"""
        if self._initialized:
            return
        
        self._initialized = True
        self.listeners = {}  # {event_type: [listeners]}
        self.event_queue = []
        self.current_event = None
    
    def subscribe(self, event_type, listener):
        """
        订阅事件
        
        Args:
            event_type: 事件类型
            listener: 监听器对象
        """
        if event_type not in self.listeners:
            self.listeners[event_type] = []
        
        if listener not in self.listeners[event_type]:
            self.listeners[event_type].append(listener)
    
    def unsubscribe(self, event_type, listener):
        """
        取消订阅
        
        Args:
            event_type: 事件类型
            listener: 监听器对象
        """
        if event_type in self.listeners:
            if listener in self.listeners[event_type]:
                self.listeners[event_type].remove(listener)
    
    def trigger(self, event_type, data=None):
        """
        触发事件
        
        Args:
            event_type: 事件类型
            data: 事件数据
        """
        event = Event(event_type, data)
        self.event_queue.append(event)
        self._process_queue()
    
    def _process_queue(self):
        """处理事件队列"""
        while self.event_queue:
            event = self.event_queue.pop(0)
            self._dispatch(event)
    
    def _dispatch(self, event):
        """
        分发事件
        
        Args:
            event: Event对象
        """
        self.current_event = event
        
        # 分发给订阅该事件类型的监听器
        if event.event_type in self.listeners:
            for listener in self.listeners[event.event_type]:
                if event.handled:
                    break
                try:
                    listener.handle_event(event)
                except Exception as e:
                    print(f"Error in listener {listener.name}: {e}")
        
        # 分发给订阅所有事件的监听器（使用'*'作为通配符）
        if '*' in self.listeners:
            for listener in self.listeners['*']:
                if event.handled:
                    break
                try:
                    listener.handle_event(event)
                except Exception as e:
                    print(f"Error in listener {listener.name}: {e}")
        
        self.current_event = None
    
    def clear(self):
        """清除所有监听器和事件"""
        self.listeners.clear()
        self.event_queue.clear()


class GameLogger(EventListener):
    """游戏日志监听器"""
    
    def __init__(self, name="GameLogger"):
        """初始化日志监听器"""
        super().__init__(name)
        self.logs = []
        self.max_logs = 100
    
    def handle_event(self, event):
        """处理事件并记录日志"""
        log_entry = self._format_event(event)
        if log_entry:
            self.logs.append(log_entry)
            
            # 限制日志数量
            if len(self.logs) > self.max_logs:
                self.logs = self.logs[-self.max_logs:]
            
            # 同时打印到控制台
            print(log_entry)
        
        return False
    
    def _format_event(self, event):
        """
        格式化事件为日志字符串
        
        Args:
            event: Event对象
            
        Returns:
            str: 格式化的日志字符串
        """
        event_type = event.event_type
        data = event.data
        
        if event_type == EVENT_DICE_ROLLED:
            player = data.get('player')
            dice1 = data.get('dice1')
            dice2 = data.get('dice2')
            is_double = data.get('is_double', False)
            return f"[骰子] {player.name if player else 'Unknown'} 掷出了 {dice1} 和 {dice2}{'（双骰！）' if is_double else ''}"
        
        elif event_type == EVENT_PLAYER_MOVED:
            player = data.get('player')
            from_pos = data.get('from')
            to_pos = data.get('to')
            passed_go = data.get('passed_go', False)
            msg = f"[移动] {player.name if player else 'Unknown'} 从位置 {from_pos} 移动到 {to_pos}"
            if passed_go:
                msg += "（经过起点，获得2000金币）"
            return msg
        
        elif event_type == EVENT_PROPERTY_BOUGHT:
            player = data.get('player')
            property_obj = data.get('property')
            price = data.get('price')
            return f"[购买] {player.name if player else 'Unknown'} 购买了 {property_obj.name if property_obj else 'Unknown'}，支付了 {price} 金币"
        
        elif event_type == EVENT_RENT_PAID:
            payer = data.get('payer')
            recipient = data.get('recipient')
            property_obj = data.get('property')
            amount = data.get('amount')
            return f"[租金] {payer.name if payer else 'Unknown'} 向 {recipient.name if recipient else 'Unknown'} 支付了 {amount} 金币的租金（{property_obj.name if property_obj else 'Unknown'}）"
        
        elif event_type == EVENT_CARD_DRAWN:
            player = data.get('player')
            card = data.get('card')
            card_type = "机会卡" if card.card_type == 'chance' else "命运卡"
            return f"[卡牌] {player.name if player else 'Unknown'} 抽到了{card_type}：{card.title}"
        
        elif event_type == EVENT_PLAYER_JAILED:
            player = data.get('player')
            reason = data.get('reason', '')
            return f"[监狱] {player.name if player else 'Unknown'} 进入了监狱！{reason}"
        
        elif event_type == EVENT_PLAYER_RELEASED:
            player = data.get('player')
            method = data.get('method', '')
            return f"[出狱] {player.name if player else 'Unknown'} 出狱了！{method}"
        
        elif event_type == EVENT_PLAYER_BANKRUPT:
            player = data.get('player')
            return f"[破产] {player.name if player else 'Unknown'} 破产了！"
        
        elif event_type == EVENT_TURN_END:
            player = data.get('player')
            turn_number = data.get('turn_number', 0)
            return f"[回合] 第 {turn_number} 回合结束 - {player.name if player else 'Unknown'} 的回合"
        
        elif event_type == EVENT_GAME_OVER:
            winner = data.get('winner')
            return f"[游戏结束] 游戏结束！{winner.name if winner else 'Unknown'} 获胜！"
        
        return None
    
    def get_recent_logs(self, count=10):
        """
        获取最近的日志
        
        Args:
            count: 日志数量
            
        Returns:
            list: 日志列表
        """
        return self.logs[-count:] if len(self.logs) >= count else self.logs
    
    def clear_logs(self):
        """清除日志"""
        self.logs.clear()


# 全局事件管理器实例
event_manager = EventManager()


def get_event_manager():
    """获取全局事件管理器"""
    return event_manager


def trigger_event(event_type, data=None):
    """
    触发事件的便捷函数
    
    Args:
        event_type: 事件类型
        data: 事件数据
    """
    event_manager.trigger(event_type, data)


def subscribe_event(event_type, listener):
    """
    订阅事件的便捷函数
    
    Args:
        event_type: 事件类型
        listener: 监听器对象
    """
    event_manager.subscribe(event_type, listener)
