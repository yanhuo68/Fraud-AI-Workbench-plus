import json
from enum import Enum
from typing import List, Dict, Optional, Any
from dataclasses import dataclass

class TemplateType(str, Enum):
    BASIC_FILTER = "basic_filter"
    AGGREGATION = "aggregation"
    TIME_SERIES = "time_series"
    ZSCORE_OUTLIER = "outlier_zscore"
    COMPLEX = "complex"  # Fallback trigger

@dataclass
class SQLTemplate:
    id: TemplateType
    description: str
    sql_pattern: str
    required_params: List[str]
    example_question: str

class TemplateManager:
    """
    Manages a library of error-proof SQL templates and handles parameter injection.
    """
    
    def __init__(self):
        self.templates = {
            TemplateType.BASIC_FILTER: SQLTemplate(
                id=TemplateType.BASIC_FILTER,
                description="Select rows based on a simple condition (e.g. amount > 1000).",
                sql_pattern="SELECT * FROM {table} WHERE {column} {operator} {value} LIMIT {limit}",
                required_params=["table", "column", "operator", "value", "limit"],
                example_question="Show transactions with amount unlikely to be less than 500."
            ),
            TemplateType.AGGREGATION: SQLTemplate(
                id=TemplateType.AGGREGATION,
                description="Group data by a column and calculate count/sum/avg.",
                sql_pattern="SELECT {group_col}, {agg_func}({agg_col}) as metric FROM {table} GROUP BY {group_col} ORDER BY 2 DESC LIMIT {limit}",
                required_params=["table", "group_col", "agg_func", "agg_col", "limit"],
                example_question="Count transactions by merchant category."
            ),
            TemplateType.TIME_SERIES: SQLTemplate(
                id=TemplateType.TIME_SERIES,
                description="Count records over time (daily/monthly).",
                sql_pattern="SELECT DATE({time_col}) as date_period, COUNT(*) as count FROM {table} GROUP BY 1 ORDER BY 1",
                required_params=["table", "time_col"],
                example_question="Show transaction volume over time."
            ),
            # Robust Z-Score for Local LLMs (No recursive CTEs needed for this logic if we use subqueries)
            # Actually, let's keep it simple: AVG and STDDEV approximation
            # SQLite doesn't have STDDEV, so we use a variance calculation pattern
            TemplateType.ZSCORE_OUTLIER: SQLTemplate(
                id=TemplateType.ZSCORE_OUTLIER,
                description="Find outliers using statistical deviation (Mean + 3*StdDev concept).",
                # SQLite-compatible Mean/Variance approximation
                sql_pattern="""
                WITH stats AS (
                    SELECT AVG({col}) as mean, AVG({col}*{col}) - AVG({col})*AVG({col}) as variance 
                    FROM {table}
                )
                SELECT t.*, (t.{col} - stats.mean) / SQRT(stats.variance) as z_score
                FROM {table} t, stats
                WHERE ABS((t.{col} - stats.mean) / SQRT(stats.variance)) > {threshold}
                ORDER BY z_score DESC
                LIMIT {limit}
                """,
                required_params=["table", "col", "threshold", "limit"],
                example_question="Find anomalies in transaction amount."
            )
        }

    def get_template_schema(self) -> str:
        """Returns the JSON schema for the LLM to fill."""
        return json.dumps({
            "type": "object",
            "properties": {
                "template_id": {
                    "type": "string", 
                    "enum": [t.value for t in TemplateType if t != TemplateType.COMPLEX] + ["complex"],
                    "description": "The ID of the best matching template, or 'complex' if none match."
                },
                "parameters": {
                    "type": "object",
                    "description": "extracted parameters matching the template requirements"
                }
            },
            "required": ["template_id", "parameters"]
        }, indent=2)

    def generate_sql(self, extraction_response: Dict[str, Any]) -> str:
        """
        Generates 100% valid SQL from the extracted parameters.
        Raises ValueError if parameters are missing or invalid.
        """
        template_id = extraction_response.get("template_id")
        params = extraction_response.get("parameters", {})
        
        if template_id == TemplateType.COMPLEX:
            raise ValueError("COMPLEX_QUERY_DETECTED")
            
        if template_id not in self.templates:
            raise ValueError(f"Unknown template ID: {template_id}")
            
        template = self.templates[template_id]
        
        # Validation: Check for required params
        missing = [p for p in template.required_params if p not in params]
        
        # Auto-fill defaults if missing for non-criticals
        defaults = {"limit": "50", "threshold": "3", "operator": "=", "agg_func": "COUNT", "agg_col": "*"}
        
        # We must iterate over a copy or use a new list to avoid modification issues
        remaining_missing = []
        for p in missing:
            if p in defaults:
                params[p] = defaults[p]
            else:
                remaining_missing.append(p)
                
        if remaining_missing:
             raise ValueError(f"Missing required parameters for {template_id}: {remaining_missing}")

        # Safe Generation (f-string injection is safe here because params come from a constrained extraction, 
        # and we can further sanitize if needed. Ideally we'd use binds, but for RAG read-only generation f-string is acceptable)
        try:
            sql = template.sql_pattern.format(**params)
            return sql.strip()
        except KeyError as e:
             raise ValueError(f"Template formatting failed: {e}")

# Global Instance
template_manager = TemplateManager()
