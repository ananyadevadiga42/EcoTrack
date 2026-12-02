
from flask import Flask, render_template, request, jsonify, send_file
import sqlite3
import os
import math
from datetime import datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
app = Flask(__name__)

DATABASE = os.path.join(app.root_path, "eco_track.db")

# Illustrative prototype emission factors
EMISSION_FACTORS = {
    "car": 0.192,
    "motorcycle": 0.103,
    "bus": 0.089,
    "train": 0.041,
    "bicycle": 0.0,
    "walking": 0.0
}

ELECTRICITY_FACTOR = 0.70
LPG_FACTOR = 3.0


# DATABASE CONNECTION
def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# CREATE DATABASE TABLE
def init_db():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS emission_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle TEXT NOT NULL,
            distance REAL NOT NULL,
            electricity REAL NOT NULL,
            lpg REAL NOT NULL,
            travel_emissions REAL NOT NULL,
            electricity_emissions REAL NOT NULL,
            lpg_emissions REAL NOT NULL,
            total_emissions REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


    
# DASHBOARD PAGE
@app.route("/")
def dashboard():
    return render_template("index.html")


# HISTORY PAGE
@app.route("/history")
def history_page():
    return render_template("history.html")


# CARBON FOOTPRINT CALCULATOR
@app.route("/calculate", methods=["POST"])
def calculate():

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid request data"}), 400

        vehicle = data.get("vehicle", "car")

        distance = float(data.get("distance", 0))
        electricity = float(data.get("electricity", 0))
        lpg = float(data.get("lpg", 0))

        if vehicle not in EMISSION_FACTORS:
            return jsonify({"error": "Invalid vehicle type"}), 400

        values = [distance, electricity, lpg]

        if not all(
            math.isfinite(value) and 0 <= value < 1000000
            for value in values
        ):
            return jsonify({
                "error": "Please enter valid non-negative values"
            }), 400

        # TRANSPORTATION EMISSIONS
        travel_emissions = (
            distance * 30 * EMISSION_FACTORS[vehicle]
        )

        # ELECTRICITY EMISSIONS
        electricity_emissions = (
            electricity * ELECTRICITY_FACTOR
        )

        # LPG EMISSIONS
        lpg_emissions = lpg * LPG_FACTOR

        # TOTAL EMISSIONS
        total = (
            travel_emissions
            + electricity_emissions
            + lpg_emissions
        )

        sources = {
            "Transportation": round(travel_emissions, 2),
            "Electricity": round(electricity_emissions, 2),
            "LPG": round(lpg_emissions, 2)
        }

        highest_source = max(sources, key=sources.get)

        created_at = datetime.now().strftime(
            "%d-%m-%Y %I:%M %p"
        )

        # SAVE RECORD TO DATABASE
        connection = get_db_connection()

        cursor = connection.execute("""
            INSERT INTO emission_records (
                vehicle,
                distance,
                electricity,
                lpg,
                travel_emissions,
                electricity_emissions,
                lpg_emissions,
                total_emissions,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            vehicle,
            distance,
            electricity,
            lpg,
            round(travel_emissions, 2),
            round(electricity_emissions, 2),
            round(lpg_emissions, 2),
            round(total, 2),
            created_at
        ))

        record_id = cursor.lastrowid

        connection.commit()
        connection.close()

        return jsonify({
            "success": True,
            "id": record_id,
            "travel": round(travel_emissions, 2),
            "electricity": round(electricity_emissions, 2),
            "lpg": round(lpg_emissions, 2),
            "total": round(total, 2),
            "highest_source": highest_source,
            "sources": sources,
            "created_at": created_at
        })

    except (TypeError, ValueError):
        return jsonify({
            "error": "Please enter valid numerical values"
        }), 400

    except sqlite3.Error:
        return jsonify({
            "error": "Database error. Please try again."
        }), 500




# HISTORY DATA API
@app.route("/api/history", methods=["GET"])
def history_data():

    connection = get_db_connection()

    records = connection.execute("""
        SELECT *
        FROM emission_records
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return jsonify([dict(record) for record in records])


# DASHBOARD EMISSIONS DATA API
@app.route("/api/dashboard/emissions", methods=["GET"])
def dashboard_emissions():

    connection = get_db_connection()

    records = connection.execute("""
        SELECT id, created_at, total_emissions
        FROM emission_records
        ORDER BY id ASC
    """).fetchall()

    connection.close()

    return jsonify([dict(record) for record in records])


# DASHBOARD EMISSION SOURCES API
@app.route("/api/dashboard/sources", methods=["GET"])
def dashboard_sources():

    connection = get_db_connection()

    record = connection.execute("""
        SELECT
            travel_emissions,
            electricity_emissions,
            lpg_emissions
        FROM emission_records
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    connection.close()

    if record is None:
        return jsonify({
            "Transportation": 0,
            "Electricity": 0,
            "LPG": 0
        })

    return jsonify({
        "Transportation": record["travel_emissions"],
        "Electricity": record["electricity_emissions"],
        "LPG": record["lpg_emissions"]
    })



# DASHBOARD OVERVIEW API
@app.route("/api/dashboard/overview", methods=["GET"])
def dashboard_overview():

    connection = get_db_connection()

    record = connection.execute("""
        SELECT
            total_emissions,
            travel_emissions,
            electricity_emissions,
            lpg_emissions,
            created_at
        FROM emission_records
        ORDER BY id DESC
        LIMIT 1
    """).fetchone()

    connection.close()

    if record is None:
        return jsonify({
            "total": 0,
            "transportation": 0,
            "electricity": 0,
            "lpg": 0,
            "created_at": None
        })

    return jsonify({
        "total": record["total_emissions"],
        "transportation": record["travel_emissions"],
        "electricity": record["electricity_emissions"],
        "lpg": record["lpg_emissions"],
        "created_at": record["created_at"]
    })


# =====================================
# CARBON FOOTPRINT PREDICTION API
# =====================================

@app.route("/api/dashboard/forecast", methods=["GET"])
def dashboard_forecast():

    connection = get_db_connection()

    records = connection.execute("""
        SELECT created_at, total_emissions
        FROM emission_records
        ORDER BY id ASC
    """).fetchall()

    connection.close()

    # No saved records
    if not records:
        return jsonify({
            "success": True,
            "forecast": [],
            "message": "No emission records available yet."
        })

    # Group emissions by calculation date
    daily_emissions = {}

    for record in records:
        try:
            record_date = datetime.strptime(
                record["created_at"],
                "%d-%m-%Y %I:%M %p"
            ).date()

            emission = float(record["total_emissions"])

            date_key = record_date.isoformat()

            daily_emissions[date_key] = (
                daily_emissions.get(date_key, 0) + emission
            )

        except (ValueError, TypeError) as error:
            print("DATE PARSING ERROR:", repr(record["created_at"]), error)
            continue

    # Sort dates
    sorted_days = sorted(daily_emissions.keys())

    if not sorted_days:
        return jsonify({
            "success": False,
            "forecast": [],
            "message": "Could not read saved calculation dates."
        })

    # Get daily emission values
    y_values = [
        daily_emissions[day]
        for day in sorted_days
    ]

    # Calculate average daily emissions
    average_emissions = sum(y_values) / len(y_values)

    # Choose forecasting method
    if len(y_values) < 7:

        # Use average baseline when historical data is limited
        method = "Average baseline based on daily records"

        predicted_values = [average_emissions] * 7

    else:

        # Calculate linear trend
        first_date = datetime.strptime(
            sorted_days[0], "%Y-%m-%d"
        ).date()

        x_values = []

        for day in sorted_days:
            current_date = datetime.strptime(
                day, "%Y-%m-%d"
            ).date()

            x_values.append(
                (current_date - first_date).days
            )

        x_mean = sum(x_values) / len(x_values)
        y_mean = sum(y_values) / len(y_values)

        numerator = sum(
            (x - x_mean) * (y - y_mean)
            for x, y in zip(x_values, y_values)
        )

        denominator = sum(
            (x - x_mean) ** 2
            for x in x_values
        )

        slope = numerator / denominator if denominator else 0

        intercept = y_mean - slope * x_mean

        last_date_for_calculation = datetime.strptime(
            sorted_days[-1], "%Y-%m-%d"
        ).date()

        predicted_values = []

        for day_number in range(1, 8):

            future_date = last_date_for_calculation.fromordinal(
                last_date_for_calculation.toordinal() + day_number
            )

            x = (future_date - first_date).days

            prediction = intercept + slope * x

            predicted_values.append(prediction)

        # If the trend produces zero or negative values,
        # use the average baseline instead
        if any(value <= 0 for value in predicted_values):

            predicted_values = [average_emissions] * 7

            method = "Average baseline due to declining trend"

        else:
            method = "Linear trend based on daily records"

    # Generate next 7 days
    last_date = datetime.strptime(
        sorted_days[-1], "%Y-%m-%d"
    ).date()

    forecast = []

    for day_number in range(1, 8):

        future_date = last_date.fromordinal(
            last_date.toordinal() + day_number
        )

        forecast.append({
            "date": future_date.strftime("%d %b"),
            "emissions": round(
                max(0, predicted_values[day_number - 1]), 2
            )
        })

    return jsonify({
        "success": True,
        "forecast": forecast,
        "historical_days": len(sorted_days),
        "average_daily_emissions": round(average_emissions, 2),
        "method": method,
        "message": (
            "Predictions are estimates based on saved daily emissions. "
            "More historical data can improve forecasting."
        )
    })


# =====================================
# DOWNLOAD CARBON FOOTPRINT PDF REPORT
# =====================================


@app.route("/download-report-v2")
def download_report():

    connection = get_db_connection()

    records = connection.execute("""
        SELECT *
        FROM emission_records
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    # Create PDF in memory
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#087f45"),
        fontSize=22,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#087f45"),
        spaceBefore=18,
        spaceAfter=10
    )

    normal_style = styles["Normal"]

    story = []

    # REPORT TITLE
    story.append(
        Paragraph("ECOTRACK CARBON FOOTPRINT REPORT", title_style)
    )

    story.append(
        Paragraph(
            "AI-Based Personal Carbon Footprint Tracking System",
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "Generated on: " +
            datetime.now().strftime("%d-%m-%Y %I:%M %p"),
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    # GET LATEST CALCULATION
    if records:

        latest = records[0]

        total = float(latest["total_emissions"])
        travel = float(latest["travel_emissions"])
        electricity = float(latest["electricity_emissions"])
        lpg = float(latest["lpg_emissions"])

        # 1. LATEST CARBON FOOTPRINT
        story.append(
            Paragraph("1. Latest Carbon Footprint", heading_style)
        )

        story.append(
            Paragraph(
                f"<b>Total Emissions: {total:.2f} kg CO2e</b>",
                normal_style
            )
        )

        story.append(Spacer(1, 10))

        # 2. EMISSION BREAKDOWN
        story.append(
            Paragraph("2. Emission Breakdown", heading_style)
        )

        breakdown_data = [
            ["Emission Source", "Emissions (kg CO2e)"],
            ["Transportation", f"{travel:.2f}"],
            ["Electricity", f"{electricity:.2f}"],
            ["LPG", f"{lpg:.2f}"],
            ["Total", f"{total:.2f}"]
        ]

        breakdown_table = Table(
            breakdown_data,
            colWidths=[3.2 * inch, 2.2 * inch]
        )

        breakdown_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#087f45")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("BACKGROUND", (0, -1), (-1, -1),
             colors.HexColor("#e1f3e8")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8)
        ]))

        story.append(breakdown_table)

        # 3. EMISSION SOURCE PERCENTAGES
        story.append(
            Paragraph("3. Emission Source Percentages", heading_style)
        )

        sources = {
            "Transportation": travel,
            "Electricity": electricity,
            "LPG": lpg
        }

        for name, value in sources.items():

            percentage = (
                (value / total) * 100 if total > 0 else 0
            )

            story.append(
                Paragraph(
                    f"{name}: {percentage:.1f}%",
                    normal_style
                )
            )

        # 4. PERSONAL RECOMMENDATION
        story.append(
            Paragraph("4. Personal Recommendation", heading_style)
        )

        if total > 0:

            highest_source = max(sources, key=sources.get)

            recommendations = {
                "Transportation":
                    "Transportation is your largest emission source. "
                    "Try public transport, carpooling, cycling or walking "
                    "for shorter journeys.",

                "Electricity":
                    "Electricity is your largest emission source. "
                    "Switch off unused appliances, use energy-efficient "
                    "lighting and reduce unnecessary electricity usage.",

                "LPG":
                    "LPG is your largest emission source. "
                    "Cook efficiently and avoid unnecessary gas consumption."
            }

            story.append(
                Paragraph(
                    f"Your highest emission source is "
                    f"<b>{highest_source}</b>.",
                    normal_style
                )
            )

            story.append(Spacer(1, 5))

            story.append(
                Paragraph(
                    recommendations[highest_source],
                    normal_style
                )
            )

        else:

            story.append(
                Paragraph(
                    "Your latest calculation has zero emissions. "
                    "Continue monitoring your daily activities.",
                    normal_style
                )
            )

    else:

        story.append(
            Paragraph("1. Latest Carbon Footprint", heading_style)
        )

        story.append(
            Paragraph(
                "No saved carbon footprint calculations are available.",
                normal_style
            )
        )

        story.append(
            Paragraph("2. Emission Breakdown", heading_style)
        )

        story.append(
            Paragraph("No emission data available.", normal_style)
        )

        story.append(
            Paragraph("3. Emission Source Percentages", heading_style)
        )

        story.append(
            Paragraph("No emission data available.", normal_style)
        )

        story.append(
            Paragraph("4. Personal Recommendation", heading_style)
        )

        story.append(
            Paragraph(
                "Complete a carbon footprint calculation to receive "
                "a personalized recommendation.",
                normal_style
            )
        )

    # 5. CALCULATION HISTORY
    story.append(
        Paragraph("5. Calculation History", heading_style)
    )

    if records:

        history_data = [
            ["Date", "Vehicle", "Transportation", "Electricity",
             "LPG", "Total"]
        ]

        for record in records:

            history_data.append([
                record["created_at"],
                record["vehicle"].capitalize(),
                f'{float(record["travel_emissions"]):.2f}',
                f'{float(record["electricity_emissions"]):.2f}',
                f'{float(record["lpg_emissions"]):.2f}',
                f'{float(record["total_emissions"]):.2f}'
            ])

        history_table = Table(
            history_data,
            colWidths=[
                1.35 * inch,
                0.75 * inch,
                1.0 * inch,
                0.85 * inch,
                0.65 * inch,
                0.75 * inch
            ],
            repeatRows=1
        )

        history_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#087f45")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("FONTSIZE", (0, 0), (-1, -1), 7)
        ]))

        story.append(history_table)

    else:

        story.append(
            Paragraph(
                "No calculation history is available yet.",
                normal_style
            )
        )

    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            "Thank you for choosing EcoTrack!",
            styles["Italic"]
        )
    )

    # BUILD PDF
    document.build(story)

    buffer.seek(0)

    response = send_file(
        buffer,
        as_attachment=True,
        download_name="EcoTrack_Detailed_Report.pdf",
        mimetype="application/pdf"
    )

    response.headers["Cache-Control"] = "no-store"

    return response



# RUN APPLICATION
if __name__ == "__main__":

    init_db()

    app.run(debug=True)
