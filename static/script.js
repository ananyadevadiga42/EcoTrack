
// =====================================
// ECOTRACK DASHBOARD JAVASCRIPT
// =====================================

console.log("EcoTrack dashboard started!");


// =====================================
// LOAD REAL DASHBOARD OVERVIEW
// =====================================

async function loadDashboardOverview() {

    try {

        const response = await fetch("/api/dashboard/overview");

        if (!response.ok) {
            throw new Error("Unable to load overview.");
        }

        const data = await response.json();

        document.getElementById("overviewTotal").textContent =
            Number(data.total).toFixed(2);

        document.getElementById("overviewTransport").textContent =
            Number(data.transportation).toFixed(2) + " kg";

        document.getElementById("overviewElectricity").textContent =
            Number(data.electricity).toFixed(2) + " kg";

        document.getElementById("overviewLPG").textContent =
            Number(data.lpg).toFixed(2) + " kg";

        document.getElementById("overviewDate").textContent =
            data.created_at
                ? "Last calculated: " + data.created_at
                : "No calculation available yet.";

    } catch (error) {

        console.error("Overview error:", error);

    }

}

loadDashboardOverview();

// =====================================
// EMISSIONS OVER TIME CHART
// =====================================


// =====================================
// EMISSIONS OVER TIME - REAL DATABASE DATA
// =====================================

async function loadEmissionsChart() {

    const canvas = document.getElementById("emissionsChart");

    try {

        const response = await fetch("/api/dashboard/emissions");

        if (!response.ok) {
            throw new Error("Unable to load emission records.");
        }

        const records = await response.json();

        // Extract dates and emission values

        const labels = records.map(record => record.created_at);

        const values = records.map(record =>
            Number(record.total_emissions)
        );

        // Display message if there are no records

        if (records.length === 0) {

            canvas.parentElement.insertAdjacentHTML(
                "beforeend",
                '<p class="empty-chart-message">No emission records available. Calculate your carbon footprint to see the chart.</p>'
            );

            return;
        }

        // Create chart using actual database records

        new Chart(canvas, {

            type: "line",

            data: {

                labels: labels,

                datasets: [{

                    label: "Carbon Emissions (kg CO₂e)",

                    data: values,

                    borderColor: "#079b50",

                    backgroundColor: "rgba(7, 155, 80, 0.13)",

                    fill: true,

                    tension: 0.4,

                    pointRadius: 5,

                    pointBackgroundColor: "#079b50"

                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: true,

                plugins: {

                    legend: {
                        display: true
                    },

                    tooltip: {

                        callbacks: {

                            label: function(context) {

                                return context.parsed.y.toFixed(2) + " kg CO₂e";

                            }

                        }

                    }

                },

                scales: {

                    y: {

                        beginAtZero: true,

                        title: {

                            display: true,

                            text: "Emissions (kg CO₂e)"

                        }

                    },

                    x: {

                        title: {

                            display: true,

                            text: "Calculation Date"

                        }

                    }

                }

            }

        });

    }

    catch (error) {

        console.error("Emissions chart error:", error);

    }

}


// LOAD ACTUAL DATABASE DATA

loadEmissionsChart();



// =====================================
// EMISSIONS FORECAST CHART
// =====================================

// =====================================
// REAL CARBON FOOTPRINT FORECAST
// =====================================

async function loadForecastChart() {

    const forecastCanvas = document.getElementById("forecastChart");

    if (!forecastCanvas) {
        console.error("Forecast chart canvas not found.");
        return;
    }

    try {

        const response = await fetch("/api/dashboard/forecast");

        if (!response.ok) {
            throw new Error("Unable to load forecast data.");
        }

        const result = await response.json();

        if (!result.success || result.forecast.length === 0) {

            forecastCanvas.parentElement.insertAdjacentHTML(
                "beforeend",
                '<p class="empty-chart-message">' +
                (result.message || "Not enough data for a forecast.") +
                '</p>'
            );

            return;
        }

        const labels = result.forecast.map(item => item.date);

        const values = result.forecast.map(
            item => Number(item.emissions)
        );
        // Calculate average predicted footprint

const average = values.reduce(
    (sum, value) => sum + value, 0
) / values.length;

document.getElementById("forecastAverage").textContent =
    average.toFixed(2);

// Display prediction information

document.getElementById("forecastMessage").textContent =
    "Based on " + result.historical_days +
    " days of saved records.";

        new Chart(forecastCanvas, {

            type: "line",

            data: {

                labels: labels,

                datasets: [{

                    label: "Predicted Emissions (kg CO₂e)",

                    data: values,

                    borderColor: "#079b50",

                    backgroundColor: "rgba(7, 155, 80, 0.1)",

                    fill: true,

                    tension: 0.4,

                    pointRadius: 5

                }]

            },

            options: {

                responsive: true,

                plugins: {

                    legend: {
                        display: true
                    },

                    tooltip: {

                        callbacks: {

                            label: function(context) {

                                return context.parsed.y.toFixed(2) +
                                    " kg CO₂e";

                            }

                        }

                    }

                },

                scales: {

                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: "Predicted Emissions (kg CO₂e)"
                        }
                    },

                    x: {
                        title: {
                            display: true,
                            text: "Upcoming Days"
                        }
                    }

                }

            }

        });

        console.log("Carbon footprint forecast loaded.");

    } catch (error) {

        console.error("Forecast error:", error);

    }

}

loadForecastChart();

// =====================================
// EMISSION SOURCES DOUGHNUT CHART - REAL DATA
// =====================================

async function loadSourceChart() {

    const sourceCanvas = document.getElementById("sourceChart");

    try {

        const response = await fetch("/api/dashboard/sources");

        if (!response.ok) {
            throw new Error("Unable to load emission sources.");
        }

        const sources = await response.json();

        const labels = [
            "Transportation",
            "Electricity",
            "LPG"
        ];

        const values = [
            Number(sources.Transportation),
            Number(sources.Electricity),
            Number(sources.LPG)
        ];

const sourceList = document.getElementById("sourceList");

const total = values.reduce((sum, value) => sum + value, 0);

const percentages = total > 0
    ? values.map(value => (value / total) * 100)
    : [0, 0, 0];

const colors = ["#3289db", "#0b9b50", "#f3bb36"];

sourceList.innerHTML = "";

labels.forEach((label, index) => {

    const paragraph = document.createElement("p");

    const marker = document.createElement("span");
    marker.textContent = "● ";
    marker.style.color = colors[index];

    const name = document.createElement("span");
    name.textContent = label + " ";

    const percentage = document.createElement("strong");
    percentage.textContent = percentages[index].toFixed(1) + "%";

    paragraph.append(marker, name, percentage);
    sourceList.appendChild(paragraph);

});


        if (values.every(value => value === 0)) {
            sourceCanvas.parentElement.insertAdjacentHTML(
                "beforeend",
                '<p class="empty-chart-message">No emission data available. Calculate your carbon footprint first.</p>'
            );
            return;
        }

        new Chart(sourceCanvas, {
            type: "doughnut",

            data: {
                labels: labels,

                datasets: [{
                    data: values,

                    backgroundColor: [
                        "#3289db",
                        "#0b9b50",
                        "#f3bb36"
                    ],

                    borderWidth: 2,
                    borderColor: "#ffffff"
                }]
            },

            options: {
                responsive: true,
                cutout: "65%",

                plugins: {
                    legend: {
                        display: true,
                        position: "bottom"
                    }
                }
            }
        });

    } catch (error) {
        console.error("Source chart error:", error);
    }
}

loadSourceChart();



// =====================================
// DYNAMIC AI INSIGHTS
// =====================================

let currentRecommendation = "";

async function loadAIInsights() {

    try {

        const response = await fetch("/api/dashboard/sources");

        if (!response.ok) {
            throw new Error("Unable to load emission data.");
        }

        const sources = await response.json();

        const entries = Object.entries(sources);

        const highest = entries.reduce((a, b) =>
            Number(a[1]) >= Number(b[1]) ? a : b
        );

        const total = entries.reduce(
            (sum, item) => sum + Number(item[1]), 0
        );

        const analysis = document.getElementById("aiAnalysis");
        const recommendation = document.getElementById("aiRecommendation");

        if (total === 0) {

            analysis.textContent =
                "No saved emissions are available yet. Complete a calculation to receive insights.";

            recommendation.textContent =
                "Start by tracking your transportation, electricity and LPG usage.";

            currentRecommendation =
                "Calculate your carbon footprint first to receive personalised recommendations.";

            return;
        }

        const percentage = (Number(highest[1]) / total) * 100;

        analysis.textContent =
            highest[0] + " is your largest emission source, contributing " +
            percentage.toFixed(1) + "% of your latest calculated footprint.";

        const tips = {

            "Transportation":
                "Try using public transport, carpooling, cycling or walking for shorter journeys.",

            "Electricity":
                "Switch off unused appliances, use energy-efficient lighting and reduce unnecessary electricity consumption.",

            "LPG":
                "Avoid unnecessary gas usage, cook efficiently and maintain your cooking appliances."
        };

        currentRecommendation = tips[highest[0]];

        recommendation.textContent = currentRecommendation;

    } catch (error) {

        console.error("AI Insights error:", error);

    }

}

loadAIInsights();


// =====================================
// VIEW AI RECOMMENDATIONS BUTTON
// =====================================

document.getElementById("tipsButton").addEventListener(
    "click",
    function() {

        alert(
            "EcoTrack Personal Recommendation:\n\n" +
            currentRecommendation
        );

    }
);



// DOWNLOAD DETAILED PDF REPORT

document.getElementById("downloadReport").addEventListener(
    "click",
    function() {
        window.location.href = "/download-report-v2";
    }
);


// =====================================
// CARBON FOOTPRINT CALCULATOR
// =====================================

const carbonForm = document.getElementById("carbonForm");

carbonForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const resultBox = document.getElementById("calculationResult");

    const errorBox = document.getElementById("errorMessage");

    const button = carbonForm.querySelector("button");

    errorBox.textContent = "";

    button.disabled = true;

    button.textContent = "Calculating...";


    const inputData = {

        vehicle: document.getElementById("vehicle").value,

        distance: Number(
            document.getElementById("distance").value
        ),

        electricity: Number(
            document.getElementById("electricity").value
        ),

        lpg: Number(
            document.getElementById("lpg").value
        )

    };


    try {

        const response = await fetch("/calculate", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(inputData)

        });


        const result = await response.json();


        if (!response.ok) {

            throw new Error(
                result.error || "Calculation failed"
            );

        }


        // DISPLAY TOTAL EMISSIONS

        document.getElementById("totalResult").textContent =

            result.total.toLocaleString("en-IN") +
            " kg CO₂e";


        // DISPLAY TRANSPORTATION

        document.getElementById("travelResult").textContent =

            result.travel + " kg CO₂e";


        // DISPLAY ELECTRICITY

        document.getElementById("electricityResult").textContent =

            result.electricity + " kg CO₂e";


        // DISPLAY LPG

        document.getElementById("lpgResult").textContent =

            result.lpg + " kg CO₂e";


        // HIGHEST EMISSION SOURCE

        document.getElementById("highestSource").textContent =

            result.highest_source;


        // SHOW RESULT

        resultBox.hidden = false;

        resultBox.scrollIntoView({

            behavior: "smooth",

            block: "nearest"

        });


    } catch (error) {

        errorBox.textContent = error.message;

        resultBox.hidden = true;


    } finally {

        button.disabled = false;

        button.textContent =
            "Calculate My Carbon Footprint";

    }

});
