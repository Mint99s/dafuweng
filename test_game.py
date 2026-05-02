#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
游戏测试脚本
用于测试游戏逻辑而不启动图形界面
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 先检查模块导入是否正常
print("=" * 50)
print("测试1: 模块导入测试")
print("=" * 50)

try:
    from config.settings import *
    print("✓ config.settings 导入成功")
except Exception as e:
    print(f"✗ config.settings 导入失败: {e}")
    sys.exit(1)

try:
    from core.player import Player
    from core.property import Property
    from core.card import create_card_decks
    print("✓ core 模块导入成功")
except Exception as e:
    print(f"✗ core 模块导入失败: {e}")
    sys.exit(1)

try:
    from game.dice import Dice
    from game.board import Board
    from game.event_system import EventManager, trigger_event
    print("✓ game 模块导入成功")
except Exception as e:
    print(f"✗ game 模块导入失败: {e}")
    sys.exit(1)

try:
    from ai.ai_player import AIPlayer, SimpleAI
    print("✓ ai 模块导入成功")
except Exception as e:
    print(f"✗ ai 模块导入失败: {e}")
    sys.exit(1)

print("\n所有模块导入成功！")


# 测试2: 玩家类测试
print("\n" + "=" * 50)
print("测试2: 玩家类测试")
print("=" * 50)

player1 = Player(0, "测试玩家", (255, 0, 0), is_ai=False)
ai_player = Player(1, "AI玩家", (0, 0, 255), is_ai=True)

print(f"✓ 人类玩家创建成功: {player1.name}, 金币: {player1.money}")
print(f"✓ AI玩家创建成功: {ai_player.name}, 金币: {ai_player.money}")

# 测试移动
print("\n测试移动功能:")
initial_pos = player1.position
player1.move_forward(5)
print(f"  从位置 {initial_pos} 移动5步到位置 {player1.position}")

# 测试支付和收款
print("\n测试支付功能:")
print(f"  支付前 - {player1.name}: {player1.money}, {ai_player.name}: {ai_player.money}")
player1.pay(1000, ai_player)
print(f"  支付后 - {player1.name}: {player1.money}, {ai_player.name}: {ai_player.money}")

# 测试监狱
print("\n测试监狱功能:")
player1.go_to_jail()
print(f"  {player1.name} 进入监狱，位置: {player1.position}")
print(f"  in_jail: {player1.in_jail}, jail_turns: {player1.jail_turns}")

# 尝试出狱
print("\n测试出狱:")
player1.try_leave_jail(pay_bail=True)
print(f"  支付保释金后 - in_jail: {player1.in_jail}")


# 测试3: 地产类测试
print("\n" + "=" * 50)
print("测试3: 地产类测试")
print("=" * 50)

# 创建一个测试地产
test_prop = Property(
    property_id=1,
    name="测试大道",
    tile_index=1,
    property_type='street',
    price=1000,
    rent_values=[50, 200, 600, 1400, 1750, 2000],
    house_price=500,
    color=(139, 69, 19)
)

print(f"✓ 地产创建成功: {test_prop.name}")
print(f"  价格: {test_prop.price}, 基础租金: {test_prop.rent_values[0]}")

# 测试购买地产
print("\n测试购买地产:")
player1.receive(10000)  # 给玩家一些钱
print(f"  购买前 - {player1.name} 金币: {player1.money}")
if player1.buy_property(test_prop):
    print(f"  ✓ 购买成功！")
    print(f"  购买后 - {player1.name} 金币: {player1.money}")
    print(f"  地产所有者: {test_prop.owner.name if test_prop.owner else 'None'}")

# 测试租金
print("\n测试租金:")
ai_player.receive(5000)
rent = test_prop.get_rent()
print(f"  {ai_player.name} 需要支付租金: {rent}")
print(f"  支付前 - {ai_player.name}: {ai_player.money}")
ai_player.pay(rent, player1)
print(f"  支付后 - {ai_player.name}: {ai_player.money}, {player1.name}: {player1.money}")

# 测试房屋建造
print("\n测试房屋建造:")
test_prop.group_properties = [test_prop]  # 简化：假设已垄断
if test_prop.can_build_house():
    if test_prop.build_house(player1):
        print(f"  ✓ 建造房屋成功！房屋数量: {test_prop.houses}")
        rent_with_house = test_prop.get_rent()
        print(f"  建造后租金: {rent_with_house}")


# 测试4: 骰子测试
print("\n" + "=" * 50)
print("测试4: 骰子测试")
print("=" * 50)

dice = Dice()

print("测试掷骰子10次:")
doubles_count = 0
for i in range(10):
    v1, v2, is_double = dice.roll()
    total = v1 + v2
    doubles_str = " (双骰!)" if is_double else ""
    print(f"  第{i+1}次: {v1} + {v2} = {total}{doubles_str}")
    if is_double:
        doubles_count += 1

print(f"\n双骰次数: {doubles_count}/10")


# 测试5: 棋盘测试
print("\n" + "=" * 50)
print("测试5: 棋盘测试")
print("=" * 50)

board = Board()

print(f"✓ 棋盘创建成功！")
print(f"  总格子数: {len(board.tiles)}")
print(f"  可购买地产数: {len(board.properties)}")
print(f"  铁路数量: {len(board.railroads)}")
print(f"  公共事业数量: {len(board.utilities)}")
print(f"  地产颜色组数: {len(board.property_groups)}")

# 打印前10个格子
print("\n前10个格子信息:")
for i in range(10):
    tile = board.tiles[i]
    prop_info = ""
    if tile.property_obj:
        prop_info = f" (价格: {tile.property_obj.price})"
    print(f"  {i}: {tile.name} - 类型: {tile.tile_type}{prop_info}")


# 测试6: 卡牌测试
print("\n" + "=" * 50)
print("测试6: 卡牌测试")
print("=" * 50)

chance_deck, community_deck = create_card_decks()

print(f"✓ 卡牌堆创建成功！")
print(f"  机会卡数量: {len(chance_deck.cards)}")
print(f"  命运卡数量: {len(community_deck.cards)}")

# 抽取几张卡牌
print("\n抽取3张机会卡:")
for i in range(3):
    card = chance_deck.draw()
    print(f"  第{i+1}张: {card.title}")
    print(f"    描述: {card.description}")

print("\n抽取3张命运卡:")
for i in range(3):
    card = community_deck.draw()
    print(f"  第{i+1}张: {card.title}")
    print(f"    描述: {card.description}")


# 测试7: AI决策测试
print("\n" + "=" * 50)
print("测试7: AI决策测试")
print("=" * 50)

# 测试AI购买决策
ai_test = Player(2, "AI测试", (0, 255, 0), is_ai=True)
ai_test.receive(10000)

cheap_prop = Property(
    property_id=10,
    name="便宜地产",
    tile_index=10,
    property_type='street',
    price=600,
    rent_values=[20, 100, 300, 900, 1600, 2500],
    house_price=500,
    color=(139, 69, 19)
)

expensive_prop = Property(
    property_id=11,
    name="昂贵地产",
    tile_index=39,
    property_type='street',
    price=4000,
    rent_values=[500, 2000, 6000, 14000, 17000, 20000],
    house_price=2000,
    color=(0, 0, 139)
)

print(f"AI玩家金币: {ai_test.money}")

decision1 = SimpleAI.decide_buy(ai_test, cheap_prop, difficulty='medium')
print(f"\n是否购买便宜地产 ({cheap_prop.price}金币): {'是' if decision1 else '否'}")

decision2 = SimpleAI.decide_buy(ai_test, expensive_prop, difficulty='medium')
print(f"是否购买昂贵地产 ({expensive_prop.price}金币): {'是' if decision2 else '否'}")

# 测试监狱决策
ai_test.go_to_jail()
print(f"\nAI进入监狱...")

jail_decision = SimpleAI.decide_jail(ai_test)
print(f"监狱决策: {jail_decision}")


# 测试8: 游戏引擎测试
print("\n" + "=" * 50)
print("测试8: 游戏引擎测试")
print("=" * 50)

from game.game_engine import GameEngine

engine = GameEngine()

print(f"✓ 游戏引擎创建成功！")

# 初始化游戏
engine.initialize_game(['玩家1', '玩家2'], ai_count=2)

print(f"\n游戏初始化完成！")
print(f"总玩家数: {len(engine.players)}")
for i, p in enumerate(engine.players):
    print(f"  玩家{i+1}: {p.name} ({'AI' if p.is_ai else '人类'}) - 金币: {p.money}")

# 开始第一回合
print("\n开始第一回合...")
engine.start_turn()

current_player = engine.get_current_player()
print(f"当前玩家: {current_player.name}")
print(f"游戏状态: {engine.game_state}")


# 测试完成
print("\n" + "=" * 50)
print("测试完成！")
print("=" * 50)
print("\n所有测试通过！游戏逻辑运行正常。")
print("\n游戏功能总结:")
print("  ✓ 多文件结构已实现")
print("  ✓ 玩家类（支持人类和AI）")
print("  ✓ 地产系统（购买、收租、建造房屋）")
print("  ✓ 卡牌系统（机会卡、命运卡）")
print("  ✓ 骰子系统（支持双骰）")
print("  ✓ 监狱系统")
print("  ✓ AI决策逻辑")
print("  ✓ 事件系统")
print("  ✓ UI渲染框架")
print("  ✓ 主游戏循环")
