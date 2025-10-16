# app.py
from flask import Flask, render_template, jsonify, request
from trend_report import build_report_api, build_report_for_target_date, build_report_for_date_range
import json
from datetime import datetime, timedelta

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("report.html")

@app.route("/api/report")
def api_report():
    target = request.args.get("date")
    data = build_report_api(target)
    return jsonify(data)

import os
import json
from datetime import datetime

@app.route("/api/generate_report", methods=["POST"])
def generate_report():
    """API endpoint to generate report based on app name and date range"""
    data = request.json
    app_name = data.get("appName", "default")
    from_date_str = data.get("fromDate")
    to_date_str = data.get("toDate")
    
    try:
        # Parse date strings to datetime objects
        from_date = datetime.strptime(from_date_str, "%Y-%m-%d")
        to_date = datetime.strptime(to_date_str, "%Y-%m-%d")
        
        # Generate report for the date range with specific app
        df, processed = build_report_for_date_range(from_date_str, to_date_str, app_name)
        
        if df is None:
            return jsonify({"error": f"No data available for {app_name} in the specified date range. Add daily JSON files to the data/{app_name.lower().replace(' ', '_')}/ folder."}), 404
            
        # Convert DataFrame to a serializable format
        report_data = df.to_dict('records')  # Convert to list of dictionaries
        
        # Create output directory if it doesn't exist
        output_dir = "output"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Also save as CSV for better usability
        import pandas as pd
        if not df.empty:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename_csv = f"{output_dir}/{app_name.lower().replace(' ', '_')}_report_{timestamp}.csv"
            df.to_csv(filename_csv, index=False)
        
        return jsonify({
            "app_name": app_name,
            "from_date": from_date_str,
            "to_date": to_date_str,
            "report_data": report_data,
            "processed_count": len(processed),
            "saved_to": filename_csv
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
