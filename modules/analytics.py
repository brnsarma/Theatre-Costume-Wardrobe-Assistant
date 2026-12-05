import sqlite3
import pandas as pd
import plotly.express as px
import os

# Safely locate the database file regardless of where the script is run from
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "wardrobe.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def costume_status_chart():
    conn = get_connection()
    # Group by the 'status' column in the costumes table
    query = "SELECT status, COUNT(*) as count FROM costumes GROUP BY status"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    fig = px.pie(df, names='status', values='count', title='Costume Status Distribution', hole=0.4)
    return fig

def assignment_by_scene_chart():
    conn = get_connection()
    # Join assignments with scenes to get the scene name
    query = """
        SELECT s.scene_name, COUNT(a.assignment_id) as total_assignments
        FROM assignments a
        JOIN scenes s ON a.scene_id = s.scene_id
        GROUP BY s.scene_name
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    fig = px.bar(df, x='scene_name', y='total_assignments', title='Assignments per Scene', color='scene_name')
    return fig

def costume_categories_chart():
    conn = get_connection()
    # Group by the 'category' column in the costumes table
    query = "SELECT category, COUNT(*) as count FROM costumes GROUP BY category"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    fig = px.treemap(df, path=['category'], values='count', title='Costume Categories')
    return fig

def alteration_trend_chart():
    conn = get_connection()
    # Assuming there is a 'date' column in the alterations table
    query = """
        SELECT alteration_date, COUNT(*) as total_alterations
        FROM alterations
        GROUP BY alteration_date
        ORDER BY alteration_date
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # If your date format is standard, this will plot correctly
    fig = px.line(df, x='alteration_date', y='total_alterations', title='Alteration Trends Over Time', markers=True)
    return fig

def performer_workload_chart():
    conn = get_connection()
    # Join assignments with performers to count how many assignments each performer has
    query = """
        SELECT p.performer_name, COUNT(a.assignment_id) as assignment_count
        FROM assignments a
        JOIN performers p ON a.performer_id = p.performer_id
        GROUP BY p.performer_name
        ORDER BY assignment_count DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    fig = px.bar(df, x='performer_name', y='assignment_count', title='Performer Workload (Assignments)', color='performer_name')
    return fig