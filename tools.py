import pandas as pd
import io
import contextlib

# Shared state so the agent remembers the dataframe across tool calls
STATE = {"df": None}

def inspect_csv(file_path: str) -> str:
    """Loads a CSV and returns its schema, nulls, and sample rows."""
    df = pd.read_csv(file_path)
    STATE["df"] = df
    
    buffer = io.StringIO()
    buffer.write(f"Shape: {df.shape[0]} rows, {df.shape[1]} columns\n")
    buffer.write(f"\nColumns & Dtypes:\n{df.dtypes.to_string()}\n")
    buffer.write(f"\nMissing Values:\n{df.isnull().sum().to_string()}\n")
    buffer.write(f"\nFirst 3 rows:\n{df.head(3).to_string()}\n")
    return buffer.getvalue()

def run_python(code: str) -> str:
    """Executes pandas transformation code on the loaded dataframe 'df'."""
    if STATE["df"] is None:
        return "Error: No CSV loaded yet. Call inspect_csv first."
    
    local_vars = {"df": STATE["df"], "pd": pd}
    output_buffer = io.StringIO()
    
    try:
        with contextlib.redirect_stdout(output_buffer):
            exec(code, {}, local_vars)
        STATE["df"] = local_vars["df"]
        out = output_buffer.getvalue()
        return f"Success.\nOutput:\n{out if out else 'No printed output.'}"
    except Exception as e:
        return f"Error encountered:\n{type(e).__name__}: {str(e)}"

def export_bi_summary(output_path: str) -> str:
    """Exports the cleaned dataframe to a CSV ready for Power BI."""
    if STATE["df"] is None:
        return "Error: No dataframe available to export."
    
    STATE["df"].to_csv(output_path, index=False)
    return f"Exported cleaned dataset ({STATE['df'].shape[0]} rows) to {output_path}"
