import pandas as pd
import re


def add_virtual_column(df, rules, new_column):
    """
    Add a virtual column to a DataFrame based on arithmetic rules.
    
    Args:
        df: Source DataFrame
        rules: String expression with column names and operators (+, -, *, /)
        new_column: Name for the new column
        
    Returns:
        DataFrame with new column, or empty DataFrame if validation fails
    """
    result_df = df.copy()
    
    # Prevent column name conflicts
    if new_column in result_df.columns:
        return pd.DataFrame()
    
    rules = rules.strip()
    
    # Validate allowed characters: alphanumeric, underscore, operators
    if not re.match(r'^[a-zA-Z0-9_\s+\-*/]+$', rules):
        return pd.DataFrame()
    
    # Extract all column names from expression
    column_pattern = re.compile(r'[a-zA-Z_][a-zA-Z0-9_]*')
    referenced_columns = set(column_pattern.findall(rules))
    
    # Verify all referenced columns exist
    missing_columns = referenced_columns - set(result_df.columns)
    if missing_columns:
        return pd.DataFrame()
    
    # Sort by length to avoid partial replacements (e.g., 'label' before 'label_one')
    expression = rules
    for col in sorted(referenced_columns, key=len, reverse=True):
        expression = re.sub(rf'\b{re.escape(col)}\b', f"result_df['{col}']", expression)
    
    try:
        try:
            result_df[new_column] = pd.eval(expression, local_dict={'result_df': result_df})
        except (SyntaxError, KeyError):
            result_df[new_column] = eval(expression)
        
        return result_df
    except (SyntaxError, KeyError, TypeError, ValueError, ZeroDivisionError):
        return pd.DataFrame()   