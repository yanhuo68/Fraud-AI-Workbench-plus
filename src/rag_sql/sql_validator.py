import re
import logging
import sqlparse
from typing import Optional

logger = logging.getLogger(__name__)

def extract_sql(text: str) -> Optional[str]:
    """
    Extracted SQL using V9 Multi-Stage Extraction (The SQL Assembler).
    1. XML Tags: <query>...</query>
    2. Gap-Aware Merge: Link first `WITH` block to first `SELECT` block.
    3. Raw Heuristic: First SELECT/WITH to last semicolon.
    """
    if not text:
        return None

    # Priority 1: XML Tags
    xml_match = re.search(r"<query>(.*?)</query>", text, re.DOTALL | re.IGNORECASE)
    if xml_match:
        return xml_match.group(1).strip()

    # Priority 2: Gap-Aware Markdown Merge
    # Find ALL code blocks
    code_blocks = re.findall(r"```(?:sql)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    
    if code_blocks:
        # Strategy: Find first WITH block, then scan forward for first SELECT block
        with_block_idx = -1
        select_block_idx = -1
        
        # 1. Find Start (WITH)
        for i, block in enumerate(code_blocks):
            if re.match(r"^\s*WITH\b", block.strip(), re.IGNORECASE):
                with_block_idx = i
                break
        
        # 2. Find End (SELECT) - ONLY if we found a WITH
        if with_block_idx != -1:
            for i in range(with_block_idx + 1, len(code_blocks)):
                block = code_blocks[i].strip()
                # Remove leading comments for check
                block_clean = re.sub(r"^\s*--.*?\n", "", block, flags=re.MULTILINE).strip()
                if re.match(r"^\s*SELECT\b", block_clean, re.IGNORECASE):
                    select_block_idx = i
                    break
            
            # 3. Merge if both found
            if select_block_idx != -1:
                block1 = code_blocks[with_block_idx].strip()
                block2 = code_blocks[select_block_idx].strip()
                # Strip trailing semicolon from block1
                block1_merged = block1.rstrip().rstrip(';')
                return f"{block1_merged} {block2}"

        # Default fallback if no merge happened: Return first valid SQL block
        for block in code_blocks:
            stripped = block.strip()
            if re.match(r"^\s*(WITH|SELECT)\b", stripped, re.IGNORECASE):
                return stripped

    # Priority 3: Raw Heuristic (The "Sledgehammer")
    # Find the first occurrence of SELECT or WITH
    start_match = re.search(r"\b(WITH|SELECT)\b", text, re.IGNORECASE)
    if start_match:
        start_pos = start_match.start()
        
        # Scan backwards to see if there is an opening parenthesis 
        # that isn't part of a word (like split_part( )
        # We start looking from just before the keyword.
        prefix = text[:start_pos].rstrip()
        if prefix and prefix.endswith('('):
             # It might be `(SELECT ...)`
             # Let's verify it's not a function like `COUNT(`
             # A simplistic check: the char before '(' should be space or empty
             pre_paren = prefix[:-1].rstrip()
             if not pre_paren or not pre_paren[-1].isalnum():
                 # Valid wrapped query, e.g. " ( SELECT"
                 # We include the parenthesis for valid syntax
                 start_pos = prefix.rfind('(')

        remaining = text[start_pos:]

        # [Sanitization]
        # Common Local LLM Pattern:
        # WITH ... );
        # [Markdown/Chatter]
        # SELECT ...;
        #
        # We want to remove the intermediate semicolon and the chatter.
        # Regex: Find `;` followed by anything (non-greedy) until `SELECT`
        # and replace with just ` SELECT`.
        # Note: We only do this if we see a WITH ... SELECT pattern.
        
        if re.match(r"^\s*WITH", remaining, re.IGNORECASE):
            # Attempt to bridge split CTEs
            # Look for: `; <garbage> SELECT`
            # Replaces with: ` SELECT`
            # The regex `r";(?:\s+|\s*.*?\n\s*)\b(SELECT)\b"` handles two cases:
            # 1. `; SELECT` (Just whitespace)
            # 2. `; ... \n SELECT` (Text followed by newline then SELECT)
            # This prevents matching "select" inside the text (e.g. "we select from...").
            cleaned = re.sub(r";(?:\s+|\s*.*?\n\s*)\b(SELECT)\b", r" \1", remaining, flags=re.DOTALL | re.IGNORECASE)
            return cleaned.strip()

        # For normal SELECTs, just return the whole thing.
        # We DO NOT truncate at the last semicolon because the LLM might have missed it,
        # or it might be an intermediate one (though we handled that above for CTEs).
        # We rely on the validator to complain if there's trailing garbage.
        return remaining.strip()
            
    return None

def validate_sql_query(query: str) -> bool:
    """Backward compatibility wrapper."""
    valid, _, _ = validate_sql_with_details(query)
    return valid

def validate_sql_with_details(query: str) -> tuple[bool, str, list[dict]]:
    """
    Detailed validation (V3: Intention-Based).
    Returns (is_valid, error_message, trace_list).
    """
    trace = []
    if not query or not query.strip():
        return False, "Empty query", trace

    # 1. Parse and ensure it's a single statement
    parsed = sqlparse.parse(query)
    trace.append({"step": "Parse", "statements": len(parsed), "query": query[:100]})
    
    if len(parsed) != 1:
        msg = f"SQL Validation Failed: Expected 1 statement, got {len(parsed)}"
        logger.warning(msg)
        return False, msg, trace
    
    stmt = parsed[0]
    
    # 2. V3: Intention Check (Token-Based instead of get_type())
    # Find the first real token that is not a comment or whitespace
    first_token = None
    for token in stmt.tokens:
        if not token.is_whitespace and not isinstance(token, sqlparse.sql.Comment):
            # If it's a bracketed list (e.g. wrapped in parentheses), 
            # we need to go inside it to find the real intention
            if isinstance(token, sqlparse.sql.Parenthesis):
                # We expect the content of parentheses to start with SELECT
                # e.g. (SELECT * FROM t)
                inner_first = None
                for inner_t in token.tokens:
                    if not inner_t.is_whitespace and not isinstance(inner_t, sqlparse.sql.Comment) and inner_t.value != '(':
                        inner_first = inner_t
                        break
                first_token = inner_first
            else:
                first_token = token
            break
            
    val_upper = first_token.value.upper() if first_token else "NONE"
    trace.append({"step": "Intention Check", "detected_start": val_upper})
    
    # Approved starting keywords for investigative queries
    approved_starts = ("SELECT", "WITH", "VALUES")
    if val_upper not in approved_starts:
        msg = f"SQL Validation Failed: Query must start with SELECT, WITH, or VALUES. Found intention: {val_upper}"
        logger.warning(msg)
        return False, msg, trace

    # 3. CTE Culmination Check (Manual)
    if val_upper == "WITH":
        # Ensure it culminates in a SELECT at the top level
        has_select = False
        # We look for a SELECT keyword in top-level tokens, skipping the first WITH
        # and skipping any identifiers (which contain the CTE definitions)
        for token in stmt.tokens:
            if not token.is_whitespace and not isinstance(token, sqlparse.sql.Comment):
                t_val = token.value.upper()
                # Skip the starting WITH itself
                if t_val == "WITH":
                    continue
                # If we find a SELECT at the top level, it's a valid culmination
                if t_val == "SELECT" and token.ttype in sqlparse.tokens.Keyword:
                    has_select = True
                    break
        
        if not has_select:
            msg = "SQL Validation Failed: WITH clause must culminate in a SELECT."
            logger.warning(msg)
            return False, msg, trace

    # 4. Token-Aware Blacklist Check (Zero-Trust)
    # REPLACE is intentionally allowed.
    forbidden_keywords = {
        "DROP", "DELETE", "INSERT", "UPDATE", "ALTER",
        "TRUNCATE", "CREATE", "GRANT", "REVOKE",
        "PRAGMA", "EXEC"
    }

    for token in stmt.flatten():
        # SKIP Literals (Strings, Numbers) and Comments
        skip = False
        if token.ttype in sqlparse.tokens.Literal or \
           token.ttype in sqlparse.tokens.Comment or \
           token.ttype in sqlparse.tokens.String:
            skip = True
        
        t_val_upper = token.value.upper()
        if not skip and t_val_upper in forbidden_keywords:
            msg = f"SQL Validation Failed: Forbidden keyword '{t_val_upper}' detected in non-literal token."
            trace.append({"step": "Blacklist Check", "token": t_val_upper, "type": str(token.ttype), "status": "FLAGGED"})
            logger.warning(f"{msg} Context: {query[:200]}")
            return False, msg, trace
        
        if not token.is_whitespace:
            trace.append({"step": "Blacklist Check", "token": t_val_upper[:20], "type": str(token.ttype), "status": "SKIPPED" if skip else "OK"})

    return True, "", trace
