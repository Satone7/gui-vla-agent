"""测试 Prompt 模板模块"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui_vla.prompt_template import PromptTemplate, PromptType, ConversationHistory


class TestPromptTemplate:
    """测试 Prompt 模板类"""

    def test_get_system_prompt_desktop(self):
        """测试获取桌面端系统提示词"""
        prompt = PromptTemplate.get_system_prompt(PromptType.COMPUTER_USE)
        assert "GUI 操作助手" in prompt
        assert "click" in prompt

    def test_get_system_prompt_mobile(self):
        """测试获取移动端系统提示词"""
        prompt = PromptTemplate.get_system_prompt(PromptType.MOBILE_USE)
        assert "移动设备" in prompt
        assert "press_home" in prompt

    def test_get_system_prompt_grounding(self):
        """测试获取定位系统提示词"""
        prompt = PromptTemplate.get_system_prompt(PromptType.GROUNDING)
        assert "定位" in prompt

    def test_build_prompt_with_history(self):
        """测试构建包含历史的提示词"""
        prompt = PromptTemplate.build_prompt_with_history(
            task="打开浏览器",
            history=[("需要点击图标", "click(start_box='(100,200)')")],
            prompt_type=PromptType.COMPUTER_USE,
            platform="WIN"
        )
        assert "打开浏览器" in prompt
        assert "WIN" in prompt
        assert "历史步骤" in prompt

    def test_build_prompt_empty_history(self):
        """测试构建无历史的提示词"""
        prompt = PromptTemplate.build_prompt_with_history(
            task="测试任务",
            history=[],
            prompt_type=PromptType.COMPUTER_USE
        )
        assert "测试任务" in prompt
        assert "无历史记录" in prompt

    def test_format_response(self):
        """测试格式化响应"""
        result = PromptTemplate.format_response(
            thought="需要点击搜索框",
            action="click(start_box='(500,100)')"
        )
        assert "Thought:" in result
        assert "Action:" in result
        assert "点击搜索框" in result

    def test_parse_response_with_thought(self):
        """测试解析包含思考的响应"""
        response = "Thought: 需要点击搜索框\nAction: click(start_box='(500,100)')"
        thought, action = PromptTemplate.parse_response(response)
        assert thought == "需要点击搜索框"
        assert action == "click(start_box='(500,100)')"

    def test_parse_response_only_action(self):
        """测试解析仅包含动作的响应"""
        response = "Action: click(start_box='(100,200)')"
        thought, action = PromptTemplate.parse_response(response)
        assert thought == ""
        assert action == "click(start_box='(100,200)')"

    def test_parse_response_plain_text(self):
        """测试解析纯文本响应"""
        response = "click(start_box='(300,400)')"
        thought, action = PromptTemplate.parse_response(response)
        assert thought == ""
        assert action == "click(start_box='(300,400)')"


class TestConversationHistory:
    """测试对话历史类"""

    def test_create_history(self):
        """测试创建历史记录"""
        history = ConversationHistory(task="测试任务")
        assert history.task == "测试任务"
        assert len(history.steps) == 0

    def test_add_step(self):
        """测试添加步骤"""
        history = ConversationHistory(task="测试任务")
        history.add_step("思考内容", "动作指令")
        assert len(history.steps) == 1
        assert history.steps[0]["thought"] == "思考内容"

    def test_to_prompt_history(self):
        """测试转换为提示词历史"""
        history = ConversationHistory(task="测试任务")
        history.add_step("思考1", "动作1")
        history.add_step("思考2", "动作2")
        prompt_history = history.to_prompt_history()
        assert len(prompt_history) == 2
        assert prompt_history[0] == ("思考1", "动作1")

    def test_get_last_step(self):
        """测试获取最后一步"""
        history = ConversationHistory(task="测试任务")
        history.add_step("步骤1", "动作1")
        history.add_step("步骤2", "动作2")
        last = history.get_last_step()
        assert last["thought"] == "步骤2"

    def test_clear_history(self):
        """测试清空历史"""
        history = ConversationHistory(task="测试任务")
        history.add_step("思考", "动作")
        history.clear()
        assert len(history.steps) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])