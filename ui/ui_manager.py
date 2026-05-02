#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
UI管理器
负责处理界面渲染、输入处理、游戏状态显示
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
import math
from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BOARD_SIZE, BOARD_MARGIN, DICE_SIZE,
    WHITE, BLACK, RED, GREEN, BLUE, YELLOW, GRAY, LIGHT_GRAY, DARK_GRAY,
    FONT_SIZE_SMALL, FONT_SIZE_MEDIUM, FONT_SIZE_LARGE, FONT_SIZE_XLARGE,
    GAME_STATE_MENU, GAME_STATE_PLAYING, GAME_STATE_ROLLING,
    GAME_STATE_MOVING, GAME_STATE_ACTION, GAME_STATE_GAME_OVER,
    PLAYER_COLORS
)
from ui.asset_generator import get_asset_generator
from game.event_system import EventListener


class Button:
    """按钮类"""
    
    def __init__(self, x, y, width, height, text, callback, 
                font=None, bg_color=LIGHT_GRAY, text_color=BLACK,
                hover_color=GRAY, border_color=BLACK):
        """
        初始化按钮
        
        Args:
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
            text: 按钮文字
            callback: 点击回调函数
            font: 字体
            bg_color: 背景色
            text_color: 文字颜色
            hover_color: 悬停色
            border_color: 边框色
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.font = font
        self.bg_color = bg_color
        self.text_color = text_color
        self.hover_color = hover_color
        self.border_color = border_color
        
        self.is_hovered = False
        self.is_visible = True
        self.is_enabled = True
    
    def handle_event(self, event):
        """
        处理事件
        
        Args:
            event: Pygame事件
            
        Returns:
            bool: 是否处理了事件
        """
        if not self.is_visible or not self.is_enabled:
            return False
        
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
            return False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                if self.callback:
                    self.callback()
                return True
        
        return False
    
    def draw(self, surface):
        """
        绘制按钮
        
        Args:
            surface: Pygame表面
        """
        if not self.is_visible:
            return
        
        # 选择颜色
        color = self.hover_color if self.is_hovered else self.bg_color
        
        if not self.is_enabled:
            color = (color[0] // 2, color[1] // 2, color[2] // 2)
        
        # 绘制背景
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, self.border_color, self.rect, 2)
        
        # 绘制文字
        if self.font:
            text_surface = self.font.render(self.text, True, self.text_color)
            text_rect = text_surface.get_rect(center=self.rect.center)
            surface.blit(text_surface, text_rect)
    
    def set_position(self, x, y):
        """设置位置"""
        self.rect.x = x
        self.rect.y = y
    
    def set_size(self, width, height):
        """设置大小"""
        self.rect.width = width
        self.rect.height = height
    
    def show(self):
        """显示按钮"""
        self.is_visible = True
    
    def hide(self):
        """隐藏按钮"""
        self.is_visible = False
    
    def enable(self):
        """启用按钮"""
        self.is_enabled = True
    
    def disable(self):
        """禁用按钮"""
        self.is_enabled = False


class Label:
    """标签类"""
    
    def __init__(self, x, y, text, font, color=BLACK, 
                center_x=False, center_y=False):
        """
        初始化标签
        
        Args:
            x: X坐标
            y: Y坐标
            text: 文字内容
            font: 字体
            color: 文字颜色
            center_x: 是否水平居中（相对于父容器）
            center_y: 是否垂直居中
        """
        self.x = x
        self.y = y
        self.text = str(text)
        self.font = font
        self.color = color
        self.center_x = center_x
        self.center_y = center_y
        self.is_visible = True
    
    def draw(self, surface, parent_rect=None):
        """
        绘制标签
        
        Args:
            surface: Pygame表面
            parent_rect: 父容器矩形（用于居中）
        """
        if not self.is_visible:
            return
        
        text_surface = self.font.render(self.text, True, self.color)
        text_rect = text_surface.get_rect()
        
        x = self.x
        y = self.y
        
        if parent_rect:
            if self.center_x:
                x = parent_rect.x + (parent_rect.width - text_rect.width) // 2
            if self.center_y:
                y = parent_rect.y + (parent_rect.height - text_rect.height) // 2
        
        surface.blit(text_surface, (x, y))
    
    def set_text(self, text):
        """设置文字"""
        self.text = str(text)


class Panel:
    """面板类"""
    
    def __init__(self, x, y, width, height, 
                bg_color=LIGHT_GRAY, border_color=BLACK, alpha=230):
        """
        初始化面板
        
        Args:
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
            bg_color: 背景色
            border_color: 边框色
            alpha: 透明度
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.bg_color = bg_color
        self.border_color = border_color
        self.alpha = alpha
        
        self.widgets = []
        self.is_visible = True
    
    def add_widget(self, widget):
        """添加控件"""
        self.widgets.append(widget)
    
    def remove_widget(self, widget):
        """移除控件"""
        if widget in self.widgets:
            self.widgets.remove(widget)
    
    def handle_event(self, event):
        """
        处理事件
        
        Args:
            event: Pygame事件
            
        Returns:
            bool: 是否处理了事件
        """
        if not self.is_visible:
            return False
        
        # 倒序处理，让顶层控件优先
        for widget in reversed(self.widgets):
            if hasattr(widget, 'handle_event'):
                if widget.handle_event(event):
                    return True
        
        return False
    
    def draw(self, surface):
        """
        绘制面板
        
        Args:
            surface: Pygame表面
        """
        if not self.is_visible:
            return
        
        # 创建临时表面用于透明度
        temp_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        
        # 填充背景
        r, g, b = self.bg_color
        temp_surface.fill((r, g, b, self.alpha))
        
        # 绘制边框
        pygame.draw.rect(temp_surface, self.border_color, 
                        (0, 0, self.rect.width, self.rect.height), 3)
        
        # 绘制到主表面
        surface.blit(temp_surface, (self.rect.x, self.rect.y))
        
        # 绘制控件
        for widget in self.widgets:
            if hasattr(widget, 'draw'):
                if hasattr(widget, 'parent_rect'):
                    widget.draw(surface, self.rect)
                else:
                    widget.draw(surface)
    
    def show(self):
        """显示面板"""
        self.is_visible = True
    
    def hide(self):
        """隐藏面板"""
        self.is_visible = False


class UIManager:
    """UI管理器"""
    
    def __init__(self, screen):
        """
        初始化UI管理器
        
        Args:
            screen: Pygame屏幕表面
        """
        self.screen = screen
        self.asset_generator = get_asset_generator()
        
        # 加载字体
        from config.settings import get_font
        self.font_small = get_font(FONT_SIZE_SMALL)
        self.font_medium = get_font(FONT_SIZE_MEDIUM)
        self.font_large = get_font(FONT_SIZE_LARGE)
        self.font_xlarge = get_font(FONT_SIZE_XLARGE)
        
        # 控件列表
        self.buttons = []
        self.panels = []
        self.labels = []
        
        # 游戏引用
        self.game_engine = None
        
        # 棋盘位置（左上对齐，给右侧留出空间）
        self.board_x = BOARD_MARGIN
        self.board_y = BOARD_MARGIN
        self.board_width = BOARD_SIZE
        self.board_height = BOARD_SIZE
        
        # 右侧区域布局参数
        self.right_panel_x = BOARD_MARGIN + BOARD_SIZE + 30
        self.right_panel_width = SCREEN_WIDTH - self.right_panel_x - 20
        
        # 创建UI元素
        self._create_ui_elements()
    
    def set_game_engine(self, game_engine):
        """
        设置游戏引擎引用
        
        Args:
            game_engine: 游戏引擎对象
        """
        self.game_engine = game_engine
    
    def _create_ui_elements(self):
        """创建UI元素"""
        # 主菜单按钮
        menu_width = 200
        menu_height = 50
        menu_x = (SCREEN_WIDTH - menu_width) // 2
        
        self.btn_start_game = Button(
            menu_x, 300, menu_width, menu_height,
            "开始游戏", self._on_start_game, self.font_medium
        )
        self.btn_quit = Button(
            menu_x, 400, menu_width, menu_height,
            "退出游戏", self._on_quit, self.font_medium
        )
        
        self.buttons.extend([self.btn_start_game, self.btn_quit])
        
        # 游戏界面按钮（右侧区域布局）
        game_btn_width = 140
        game_btn_height = 40
        
        # 骰子位置（右侧区域顶部居中）
        self.dice_x = self.right_panel_x + (self.right_panel_width - DICE_SIZE * 2 - 20) // 2
        self.dice_y = 40
        
        # 按钮起始Y位置（骰子下方）
        button_start_y = self.dice_y + DICE_SIZE + 30
        
        # 按钮X位置（右侧区域居中）
        button_x = self.right_panel_x + (self.right_panel_width - game_btn_width) // 2
        
        self.btn_roll_dice = Button(
            button_x, button_start_y, game_btn_width, game_btn_height,
            "掷骰子", self._on_roll_dice, self.font_medium
        )
        
        # 购买按钮（在掷骰子按钮下方）
        self.btn_buy_yes = Button(
            button_x, button_start_y + 60, game_btn_width, game_btn_height,
            "购买", self._on_buy_yes, self.font_medium,
            bg_color=GREEN
        )
        
        self.btn_buy_no = Button(
            button_x, button_start_y + 110, game_btn_width, game_btn_height,
            "放弃", self._on_buy_no, self.font_medium,
            bg_color=RED
        )
        
        # 监狱相关按钮（与购买按钮同位置，会根据状态切换显示）
        self.btn_use_jail_card = Button(
            button_x, button_start_y + 60, game_btn_width, game_btn_height,
            "使用出狱卡", self._on_use_jail_card, self.font_medium
        )
        
        self.btn_pay_bail = Button(
            button_x, button_start_y + 110, game_btn_width, game_btn_height,
            "支付保释金", self._on_pay_bail, self.font_medium
        )
        
        self.btn_roll_jail = Button(
            button_x, button_start_y + 160, game_btn_width, game_btn_height,
            "掷骰子尝试", self._on_roll_jail, self.font_medium
        )
        
        self.btn_next_turn = Button(
            button_x, button_start_y + 60, game_btn_width, game_btn_height,
            "下一回合", self._on_next_turn, self.font_medium
        )
        
        # 返回菜单按钮（右下角）
        self.btn_menu = Button(
            button_x, SCREEN_HEIGHT - 60, game_btn_width, game_btn_height,
            "返回菜单", self._on_menu, self.font_medium
        )
        
        # 信息面板位置（按钮下方）
        self.info_panel_y = button_start_y + 220
        self.info_panel_height = SCREEN_HEIGHT - self.info_panel_y - 80
        
        # 游戏结束按钮
        self.btn_play_again = Button(
            (SCREEN_WIDTH - 200) // 2, 450, 200, 50,
            "再玩一次", self._on_play_again, self.font_medium
        )
        
        # 初始隐藏游戏按钮
        self._hide_game_buttons()
    
    def _hide_game_buttons(self):
        """隐藏游戏按钮"""
        self.btn_roll_dice.hide()
        self.btn_buy_yes.hide()
        self.btn_buy_no.hide()
        self.btn_use_jail_card.hide()
        self.btn_pay_bail.hide()
        self.btn_roll_jail.hide()
        self.btn_next_turn.hide()
        self.btn_menu.hide()
        self.btn_play_again.hide()
    
    def _show_main_menu_buttons(self):
        """显示主菜单按钮"""
        self.btn_start_game.show()
        self.btn_quit.show()
    
    def _hide_main_menu_buttons(self):
        """隐藏主菜单按钮"""
        self.btn_start_game.hide()
        self.btn_quit.hide()
    
    # 按钮回调函数
    def _on_start_game(self):
        """开始游戏按钮回调"""
        if self.game_engine:
            # 默认1个人类玩家 + 3个AI玩家
            self.game_engine.initialize_game(['玩家1'], ai_count=3)
            self.game_engine.start_turn()
    
    def _on_quit(self):
        """退出游戏按钮回调"""
        pygame.event.post(pygame.event.Event(pygame.QUIT))
    
    def _on_roll_dice(self):
        """掷骰子按钮回调"""
        if self.game_engine and self.game_engine.game_state == GAME_STATE_ROLLING:
            current_player = self.game_engine.get_current_player()
            
            # 如果是AI玩家，自动处理
            if current_player.is_ai:
                return
            
            self.game_engine.roll_dice()
    
    def _on_buy_yes(self):
        """购买确认按钮回调"""
        if self.game_engine:
            self.game_engine.handle_action('buy_yes')
    
    def _on_buy_no(self):
        """放弃购买按钮回调"""
        if self.game_engine:
            self.game_engine.handle_action('buy_no')
    
    def _on_use_jail_card(self):
        """使用出狱卡按钮回调"""
        if self.game_engine:
            self.game_engine.handle_action('use_jail_card')
    
    def _on_pay_bail(self):
        """支付保释金按钮回调"""
        if self.game_engine:
            self.game_engine.handle_action('pay_bail')
    
    def _on_roll_jail(self):
        """掷骰子尝试出狱按钮回调"""
        if self.game_engine:
            self.game_engine.handle_action('roll_jail')
    
    def _on_next_turn(self):
        """下一回合按钮回调"""
        if self.game_engine:
            self.game_engine.end_turn()
    
    def _on_menu(self):
        """返回菜单按钮回调"""
        if self.game_engine:
            self.game_engine.game_state = GAME_STATE_MENU
            self._hide_game_buttons()
            self._show_main_menu_buttons()
    
    def _on_play_again(self):
        """再玩一次按钮回调"""
        if self.game_engine:
            self.game_engine.game_state = GAME_STATE_MENU
            self.btn_play_again.hide()
            self._show_main_menu_buttons()
    
    def handle_event(self, event):
        """
        处理事件
        
        Args:
            event: Pygame事件
            
        Returns:
            bool: 是否处理了事件
        """
        # 处理按钮事件
        for button in self.buttons:
            if button.handle_event(event):
                return True
        
        # 处理面板事件
        for panel in self.panels:
            if panel.handle_event(event):
                return True
        
        return False
    
    def update(self):
        """更新UI状态"""
        if not self.game_engine:
            return
        
        game_state = self.game_engine.game_state
        current_player = self.game_engine.get_current_player()
        
        # 根据游戏状态更新按钮可见性
        if game_state == GAME_STATE_MENU:
            self._hide_game_buttons()
            self._show_main_menu_buttons()
            self.btn_play_again.hide()
        
        elif game_state == GAME_STATE_GAME_OVER:
            self._hide_game_buttons()
            self._hide_main_menu_buttons()
            self.btn_play_again.show()
        
        elif game_state == GAME_STATE_ROLLING:
            self._hide_game_buttons()
            self._hide_main_menu_buttons()
            self.btn_menu.show()
            
            if current_player and not current_player.is_ai:
                self.btn_roll_dice.show()
                
                # 检查是否在监狱
                if current_player.in_jail:
                    self.btn_roll_dice.hide()
                    
                    if current_player.has_get_out_of_jail_free:
                        self.btn_use_jail_card.show()
                    
                    if current_player.can_afford(500):
                        self.btn_pay_bail.show()
                    
                    self.btn_roll_jail.show()
            else:
                # AI玩家自动掷骰子
                self.btn_roll_dice.disable()
        
        elif game_state == GAME_STATE_ACTION:
            self._hide_game_buttons()
            self._hide_main_menu_buttons()
            self.btn_menu.show()
            
            action = self.game_engine.current_action
            
            if action == 'buy_property':
                if current_player and not current_player.is_ai:
                    self.btn_buy_yes.show()
                    self.btn_buy_no.show()
        
        elif game_state == GAME_STATE_MOVING:
            self._hide_game_buttons()
            self._hide_main_menu_buttons()
            self.btn_menu.show()
        
        elif game_state == GAME_STATE_PLAYING:
            self._hide_game_buttons()
            self._hide_main_menu_buttons()
            self.btn_menu.show()
    
    def draw(self):
        """绘制UI"""
        # 绘制背景
        self.screen.fill((240, 240, 240))
        
        if self.game_engine:
            game_state = self.game_engine.game_state
            
            if game_state == GAME_STATE_MENU:
                self._draw_menu_screen()
            elif game_state == GAME_STATE_GAME_OVER:
                self._draw_game_over_screen()
            else:
                self._draw_game_screen()
        else:
            self._draw_menu_screen()
        
        # 绘制按钮
        for button in self.buttons:
            button.draw(self.screen)
        
        # 绘制面板
        for panel in self.panels:
            panel.draw(self.screen)
    
    def _draw_menu_screen(self):
        """绘制菜单界面"""
        # 标题
        title_surface = self.font_xlarge.render("大富翁", True, (50, 50, 150))
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_surface, title_rect)
        
        # 副标题
        subtitle_surface = self.font_large.render("简化版", True, (100, 100, 100))
        subtitle_rect = subtitle_surface.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(subtitle_surface, subtitle_rect)
        
        # 装饰性棋盘预览
        self._draw_mini_board()
    
    def _draw_mini_board(self):
        """绘制迷你棋盘预览"""
        mini_size = 200
        mini_x = (SCREEN_WIDTH - mini_size) // 2
        mini_y = 500
        
        # 绘制简单的棋盘边框
        pygame.draw.rect(self.screen, (200, 200, 200), 
                        (mini_x, mini_y, mini_size, mini_size))
        pygame.draw.rect(self.screen, BLACK, 
                        (mini_x, mini_y, mini_size, mini_size), 2)
        
        # 绘制角落
        corner_size = 40
        colors = [GREEN, RED, BLUE, YELLOW]
        corners = [
            (mini_x, mini_y),
            (mini_x + mini_size - corner_size, mini_y),
            (mini_x, mini_y + mini_size - corner_size),
            (mini_x + mini_size - corner_size, mini_y + mini_size - corner_size)
        ]
        
        for i, (x, y) in enumerate(corners):
            pygame.draw.rect(self.screen, colors[i], (x, y, corner_size, corner_size))
            pygame.draw.rect(self.screen, BLACK, (x, y, corner_size, corner_size), 1)
    
    def _draw_game_screen(self):
        """绘制游戏界面"""
        # 绘制棋盘
        if self.game_engine:
            self.game_engine.board.draw(
                self.screen, 
                self.board_x, 
                self.board_y, 
                self.board_width
            )
            
            # 绘制玩家
            self._draw_players()
            
            # 绘制骰子
            self._draw_dice()
        
        # 绘制右侧信息面板
        self._draw_info_panel()
        
        # 绘制游戏消息
        self._draw_game_message()
    
    def _draw_players(self):
        """绘制玩家"""
        if not self.game_engine:
            return
        
        board = self.game_engine.board
        
        # 计算每个位置的玩家数量（用于堆叠显示）
        position_counts = {}
        
        for player in self.game_engine.players:
            if player.is_bankrupt:
                continue
            
            pos = player.position
            if pos not in position_counts:
                position_counts[pos] = 0
            position_counts[pos] += 1
        
        # 绘制每个玩家
        position_offsets = {}
        
        for player in self.game_engine.players:
            if player.is_bankrupt:
                continue
            
            pos = player.position
            
            # 获取格子中心
            center_x, center_y = board.get_tile_center(pos)
            
            # 计算偏移量（用于堆叠多个玩家）
            if pos not in position_offsets:
                position_offsets[pos] = 0
            
            offset = position_offsets[pos]
            position_offsets[pos] += 1
            
            # 调整位置
            count = position_counts[pos]
            if count > 1:
                # 多个玩家时，分散排列
                angle = (offset / count) * 3.14 * 2
                radius = 15
                center_x += int(radius * math.cos(angle))
                center_y += int(radius * math.sin(angle))
            
            # 生成并绘制玩家图标
            token_size = 25
            token = self.asset_generator.get_player_token(player.color)
            
            # 缩放图标
            token = pygame.transform.scale(token, (token_size, token_size))
            
            # 绘制图标
            token_rect = token.get_rect(center=(center_x, center_y))
            self.screen.blit(token, token_rect)
            
            # 绘制边框（当前玩家高亮）
            if player == self.game_engine.get_current_player():
                pygame.draw.rect(self.screen, YELLOW, token_rect, 3)
    
    def _draw_dice(self):
        """绘制骰子"""
        if not self.game_engine:
            return
        
        dice = self.game_engine.dice
        
        # 使用新的布局位置
        dice_x = self.dice_x
        dice_y = self.dice_y
        
        # 设置骰子位置
        dice.set_position(dice_x, dice_y, dice_x + DICE_SIZE + 20, dice_y)
        
        # 绘制骰子
        dice.draw_both(self.screen)
        
        # 显示骰子值
        if dice.value1 > 0 and dice.value2 > 0:
            total_text = f"总和: {dice.value1 + dice.value2}"
            if dice.is_double:
                total_text += " (双骰!)"
            
            text_surface = self.font_medium.render(total_text, True, BLACK)
            # 文字居中显示在骰子下方
            text_rect = text_surface.get_rect(
                center=(self.right_panel_x + self.right_panel_width // 2, 
                        dice_y + DICE_SIZE + 15)
            )
            self.screen.blit(text_surface, text_rect)
    
    def _draw_info_panel(self):
        """绘制信息面板"""
        if not self.game_engine:
            return
        
        # 使用新的布局参数
        panel_x = self.right_panel_x
        panel_y = self.info_panel_y
        panel_width = self.right_panel_width
        panel_height = self.info_panel_height
        
        # 绘制面板背景
        pygame.draw.rect(self.screen, LIGHT_GRAY, 
                        (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(self.screen, BLACK, 
                        (panel_x, panel_y, panel_width, panel_height), 2)
        
        # 标题
        title_surface = self.font_medium.render("玩家信息", True, BLACK)
        title_rect = title_surface.get_rect(center=(panel_x + panel_width // 2, panel_y + 20))
        self.screen.blit(title_surface, title_rect)
        
        # 计算每个玩家信息区域的高度
        num_players = len(self.game_engine.players)
        if num_players > 0:
            player_area_height = (panel_height - 60) // num_players
            # 确保最小高度
            player_area_height = max(player_area_height, 70)
        
        # 绘制每个玩家信息
        y_offset = 50
        for player in self.game_engine.players:
            # 检查是否超出面板
            if y_offset + player_area_height > panel_y + panel_height:
                break
            
            # 当前玩家高亮背景
            if player == self.game_engine.get_current_player():
                # 绘制高亮背景
                highlight_rect = pygame.Rect(
                    panel_x + 5, y_offset - 5, 
                    panel_width - 10, player_area_height
                )
                # 使用玩家颜色的透明版本
                s = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
                s.fill((*player.color, 60))
                self.screen.blit(s, (highlight_rect.x, highlight_rect.y))
                pygame.draw.rect(self.screen, player.color, highlight_rect, 2)
            
            # 绘制玩家颜色条
            color_bar_height = 6
            pygame.draw.rect(self.screen, player.color,
                            (panel_x + 10, y_offset, panel_width - 20, color_bar_height))
            
            # 玩家名称
            name_text = f"{player.name}"
            if player.is_ai:
                name_text += " (AI)"
            if player.is_bankrupt:
                name_text += " [破产]"
            
            name_surface = self.font_small.render(name_text, True, BLACK)
            self.screen.blit(name_surface, (panel_x + 15, y_offset + 12))
            
            # 金币
            money_text = f"金币: {player.money}"
            money_surface = self.font_small.render(money_text, True, (0, 120, 0))
            self.screen.blit(money_surface, (panel_x + 15, y_offset + 30))
            
            # 地产数量
            prop_text = f"地产: {len(player.properties)}"
            prop_surface = self.font_small.render(prop_text, True, (100, 0, 100))
            self.screen.blit(prop_surface, (panel_x + panel_width // 2, y_offset + 30))
            
            # 监狱状态
            if player.in_jail:
                jail_text = f"监狱: {player.jail_turns + 1}/3"
                jail_surface = self.font_small.render(jail_text, True, RED)
                self.screen.blit(jail_surface, (panel_x + 15, y_offset + 48))
            
            y_offset += player_area_height
        
        # 回合信息
        turn_text = f"回合: {self.game_engine.turn_number}"
        turn_surface = self.font_medium.render(turn_text, True, BLACK)
        turn_rect = turn_surface.get_rect(
            center=(panel_x + panel_width // 2, panel_y + panel_height - 25)
        )
        self.screen.blit(turn_surface, turn_rect)
    
    def _draw_game_message(self):
        """绘制游戏消息"""
        if not self.game_engine:
            return
        
        message = self.game_engine.action_message
        
        if message:
            # 消息面板（放在棋盘下方，右侧区域也可以利用）
            panel_x = self.board_x
            panel_y = self.board_y + self.board_height + 10
            panel_width = SCREEN_WIDTH - panel_x - 20  # 用满剩余宽度
            panel_height = 50
            
            # 确保不超出屏幕
            if panel_y + panel_height > SCREEN_HEIGHT - 5:
                panel_y = SCREEN_HEIGHT - panel_height - 5
            
            pygame.draw.rect(self.screen, (235, 235, 255),
                            (panel_x, panel_y, panel_width, panel_height))
            pygame.draw.rect(self.screen, (100, 100, 200),
                            (panel_x, panel_y, panel_width, panel_height), 2)
            
            # 绘制消息文字（支持自动换行）
            self._draw_wrapped_text(
                message, 
                panel_x + 10, 
                panel_y + 10, 
                panel_width - 20,
                panel_height - 20,
                self.font_medium,
                (50, 50, 100)
            )
    
    def _draw_wrapped_text(self, text, x, y, max_width, max_height, font, color):
        """
        绘制自动换行的文字
        
        Args:
            text: 文字内容
            x: 起始X坐标
            y: 起始Y坐标
            max_width: 最大宽度
            max_height: 最大高度
            font: 字体
            color: 颜色
        """
        words = text.split(' ')
        lines = []
        current_line = ""
        
        for word in words:
            # 测试当前行加上这个词是否超出宽度
            test_line = current_line + " " + word if current_line else word
            test_surface = font.render(test_line, True, color)
            
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        # 添加最后一行
        if current_line:
            lines.append(current_line)
        
        # 计算行高
        line_height = font.get_linesize()
        
        # 垂直居中
        total_height = len(lines) * line_height
        start_y = y + (max_height - total_height) // 2
        
        # 绘制每一行
        for i, line in enumerate(lines):
            text_surface = font.render(line, True, color)
            # 水平居中
            text_x = x + (max_width - text_surface.get_width()) // 2
            self.screen.blit(text_surface, (text_x, start_y + i * line_height))
    
    def _draw_game_over_screen(self):
        """绘制游戏结束界面"""
        # 背景
        self.screen.fill((240, 240, 240))
        
        # 标题
        title_surface = self.font_xlarge.render("游戏结束!", True, RED)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_surface, title_rect)
        
        # 获胜者
        if self.game_engine:
            winner = self.game_engine.get_winner()
            
            if winner:
                # 获胜者颜色条
                bar_width = 400
                bar_height = 80
                bar_x = (SCREEN_WIDTH - bar_width) // 2
                bar_y = 250
                
                pygame.draw.rect(self.screen, winner.color,
                                (bar_x, bar_y, bar_width, bar_height))
                pygame.draw.rect(self.screen, BLACK,
                                (bar_x, bar_y, bar_width, bar_height), 3)
                
                # 获胜者名称
                winner_text = f"{winner.name} 获胜!"
                winner_surface = self.font_large.render(winner_text, True, WHITE)
                winner_rect = winner_surface.get_rect(
                    center=(bar_x + bar_width // 2, bar_y + bar_height // 2)
                )
                self.screen.blit(winner_surface, winner_rect)
                
                # 净资产
                net_worth = winner.get_net_worth()
                net_text = f"净资产: {net_worth} 金币"
                net_surface = self.font_medium.render(net_text, True, BLACK)
                net_rect = net_surface.get_rect(center=(SCREEN_WIDTH // 2, 380))
                self.screen.blit(net_surface, net_rect)
        
        # 绘制按钮
        self.btn_play_again.draw(self.screen)
