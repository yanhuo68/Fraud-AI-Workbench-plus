"""
Test suite for Agent functionality
Tests the ReAct agent, tools, and execution tracing
"""

import pytest
from agents.tools import query_fraud_database, consult_knowledge_base
from unittest.mock import Mock, patch


def test_query_fraud_database_tool():
    """Test SQL query tool for agents"""
    # Mock the run_sql_query function
    with patch('agents.tools.run_sql_query') as mock_sql:
        mock_sql.return_value = (
            Mock(to_string=lambda: "Result: 10 transactions"),
            ['col1', 'col2']
        )
        
        result = query_fraud_database.invoke("SELECT COUNT(*) FROM transactions")
        assert "10 transactions" in result
        mock_sql.assert_called_once()


def test_consult_knowledge_base_tool():
    """Test RAG knowledge base tool for agents"""
    # Mock the answer_kb_question function
    with patch('agents.tools.answer_kb_question') as mock_kb:
        mock_kb.return_value = {
            'answer': 'Fraud detection uses multiple signals',
            'contexts': []
        }
        
        result = consult_knowledge_base.invoke("What is fraud detection?")
        assert "Fraud detection" in str(result)
        mock_kb.assert_called_once()


def test_agent_state_schema():
    """Test that agent state schema has required fields"""
    from agents.fraud_agent import AgentState
    
    # Check required fields
    required_fields = ['messages', 'input', 'llm', 'remaining_steps']
    
    # AgentState should be a TypedDict, check annotations
    assert hasattr(AgentState, '__annotations__')
    for field in required_fields:
        assert field in AgentState.__annotations__


def test_tool_error_handling():
    """Test that tools handle errors gracefully"""
    # Test SQL tool with invalid query
    with patch('agents.tools.run_sql_query') as mock_sql:
        mock_sql.side_effect = Exception("SQL error")
        
        result = query_fraud_database.invoke("INVALID SQL")
        
        assert "Error" in result or "error" in result.lower()


def test_graph_structure_extraction():
    """Test graph structure extraction from compiled graphs"""
    from agents.graph_visualizer import extract_graph_structure
    from unittest.mock import Mock
    
    # Create mock graph
    mock_graph = Mock()
    mock_graph.nodes = {'node1': {}, 'node2': {}, 'node3': {}}
    mock_graph.edges = [
        Mock(source='node1', target='node2'),
        Mock(source='node2', target='node3')
    ]
    
    # Mock get_graph method
    mock_compiled = Mock()
    mock_compiled.get_graph.return_value = mock_graph
    
    # Extract structure
    structure = extract_graph_structure(mock_compiled)
    
    # Assertions
    assert 'nodes' in structure
    assert 'edges' in structure
    assert len(structure['nodes']) == 3
    assert len(structure['edges']) == 2
    assert ('node1', 'node2') in structure['edges']


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
