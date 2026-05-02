#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
大富翁游戏 - 主程序入口
简化版大富翁游戏，使用Pygame开发
"""

import sys
import os
import io

# 解决Windows控制台乱码问题
if sys.platform == 'win32':
    # 设置环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    # 尝试设置控制台编码
    try:
        import subprocess
        subprocess.run(['chcp', '65001'], shell=True, capture_output=True)
    except:
        pass
    
    # 使用更安全的方式包装stdout/stderr
    try:
        # 检查stdout是否已经是TextIOWrapper
        if hasattr(sys.stdout, 'buffer'):
            # 重新包装stdout以支持UTF-8
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass

# 确保能找到模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame
from config.settings import (
    init_pygame, SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    GAME_STATE_MENU, GAME_STATE_ROLLING, GAME_STATE_MOVING,
    GAME_STATE_ACTION, GAME_STATE_PLAYING, GAME_STATE_GAME_OVER
)
from game.game_engine import GameEngine
from game.event_system import GameLogger, trigger_event, subscribe_event, EVENT_TURN_END
from ui.ui_manager import UIManager
from ai.ai_player import SimpleAI


class MonopolyGame:
    """大富翁游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        # 初始化Pygame
        self.screen = init_pygame()
        self.clock = pygame.time.Clock()
        self.running = True
        
        # 创建游戏引擎
        self.game_engine = GameEngine()
        
        # 创建UI管理器
        self.ui_manager = UIManager(self.screen)
        self.ui_manager.set_game_engine(self.game_engine)
        
        # 创建游戏日志
        self.game_logger = GameLogger()
        self._setup_logging()
        
        # AI决策延迟（毫秒）
        self.ai_delay = 500
        self.last_ai_action_time = 0
        
        print("大富翁游戏初始化完成！")
        print("按 '开始游戏' 按钮开始游戏")
    
    def _setup_logging(self):
        """设置日志记录"""
        # 订阅所有事件
        subscribe_event('*', self.game_logger)
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            
            # 让UI管理器处理事件
            if self.ui_manager.handle_event(event):
                continue
            
            # 键盘事件
            if event.type == pygame.KEYDOWN:
                self._handle_keyboard(event)
    
    def _handle_keyboard(self, event):
        """
        处理键盘事件
        
        Args:
            event: Pygame键盘事件
        """
        # 空格键 - 掷骰子/确认
        if event.key == pygame.K_SPACE:
            if self.game_engine.game_state == GAME_STATE_ROLLING:
                current_player = self.game_engine.get_current_player()
                if current_player and not current_player.is_ai:
                    self.game_engine.roll_dice()
            
            elif self.game_engine.game_state == GAME_STATE_ACTION:
                # 默认购买（简化操作）
                if self.game_engine.current_action == 'buy_property':
                    self.game_engine.handle_action('buy_yes')
        
        # ESC键 - 返回菜单
        elif event.key == pygame.K_ESCAPE:
            if self.game_engine.game_state != GAME_STATE_MENU:
                self.game_engine.game_state = GAME_STATE_MENU
                self.ui_manager._hide_game_buttons()
                self.ui_manager._show_main_menu_buttons()
        
        # Q键 - 退出
        elif event.key == pygame.K_q:
            self.running = False
    
    def update(self):
        """更新游戏状态"""
        # 更新UI状态
        self.ui_manager.update()
        
        # 更新游戏引擎动画
        if self.game_engine.is_animating:
            self.game_engine.update_animation()
        
        # 处理AI玩家
        self._handle_ai_players()
    
    def _handle_ai_players(self):
        """处理AI玩家的自动决策"""
        current_player = self.game_engine.get_current_player()
        
        if not current_player or not current_player.is_ai:
            return
        
        # 获取当前时间
        current_time = pygame.time.get_ticks()
        
        # 添加延迟，让AI动作可见
        if current_time - self.last_ai_action_time < self.ai_delay:
            return
        
        self.last_ai_action_time = current_time
        
        game_state = self.game_engine.game_state
        
        if game_state == GAME_STATE_ROLLING:
            # AI掷骰子
            if not self.game_engine.is_animating:
                print(f"[AI] {current_player.name} 掷骰子...")
                self.game_engine.roll_dice()
        
        elif game_state == GAME_STATE_ACTION:
            # AI处理动作
            action = self.game_engine.current_action
            
            if action == 'buy_property':
                # AI决定是否购买
                position = current_player.position
                tile = self.game_engine.board.get_tile(position)
                
                if tile.property_obj:
                    decision = SimpleAI.decide_buy(
                        current_player, 
                        tile.property_obj,
                        difficulty='medium'
                    )
                    
                    if decision:
                        print(f"[AI] {current_player.name} 决定购买 {tile.property_obj.name}")
                        self.game_engine.handle_action('buy_yes')
                    else:
                        print(f"[AI] {current_player.name} 决定不购买 {tile.property_obj.name}")
                        self.game_engine.handle_action('buy_no')
            
            elif action == 'jail_choice':
                # AI决定监狱行动
                decision = SimpleAI.decide_jail(current_player)
                print(f"[AI] {current_player.name} 决定: {decision}")
                self.game_engine.handle_action(decision)
    
    def render(self):
        """渲染游戏画面"""
        # 清除屏幕
        self.screen.fill((240, 240, 240))
        
        # 让UI管理器绘制
        self.ui_manager.draw()
        
        # 更新显示
        pygame.display.flip()
    
    def run(self):
        """运行游戏主循环"""
        print("\n游戏主循环开始...")
        print("操作说明:")
        print("  - 点击按钮进行操作")
        print("  - 空格键: 掷骰子/确认购买")
        print("  - ESC键: 返回菜单")
        print("  - Q键: 退出游戏")
        print()
        
        while self.running:
            # 控制帧率
            self.clock.tick(FPS)
            
            # 处理事件
            self.handle_events()
            
            # 更新游戏状态
            self.update()
            
            # 渲染
            self.render()
        
        # 退出游戏
        self.quit()
    
    def quit(self):
        """退出游戏"""
        print("\n游戏结束，感谢游玩！")
        pygame.quit()
        sys.exit(0)


def main():
    """主函数"""
    # 检查Pygame版本
    print(f"Pygame版本: {pygame.version.ver}")
    print(f"Python版本: {sys.version}")
    print()
    
    # 创建游戏实例并运行
    game = MonopolyGame()
    game.run()


if __name__ == "__main__":
    main()
