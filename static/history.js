
// =====================================
// ECOTRACK HISTORY PAGE
// =====================================


// LOAD SAVED HISTORY

async function loadHistory() {

    const tableBody = document.getElementById("historyTableBody");

    const message = document.getElementById("historyMessage");


    try {

        message.textContent = "Loading saved records...";


        const response = await fetch("/api/history");


        if (!response.ok) {

            throw new Error("Unable to load history records.");

        }


        const records = await response.json();


        // CLEAR OLD TABLE DATA

        tableBody.replaceChildren();


        // UPDATE TOTAL RECORDS

        document.getElementById("recordCount").textContent =

            records.length;


        // CALCULATE AVERAGE AND LATEST EMISSIONS

        if (records.length > 0) {

            const total = records.reduce(

                function(sum, record) {

                    return sum + Number(record.total_emissions);

                },

                0

            );


            const average = total / records.length;


            document.getElementById("averageEmission").textContent =

                average.toFixed(2) + " kg";


            document.getElementById("latestEmission").textContent =

                Number(records[0].total_emissions).toFixed(2) + " kg";


        } else {

            document.getElementById("averageEmission").textContent = "0 kg";

            document.getElementById("latestEmission").textContent = "0 kg";

        }


        // DISPLAY EMPTY MESSAGE

        if (records.length === 0) {

            const row = document.createElement("tr");

            const cell = document.createElement("td");


            cell.colSpan = 10;

            cell.textContent = "No saved calculations found.";


            row.appendChild(cell);

            tableBody.appendChild(row);


            message.textContent = "Your history is currently empty.";

            return;

        }


        // DISPLAY SAVED DATABASE RECORDS

        records.forEach(function(record) {


            const row = document.createElement("tr");


            const values = [

                record.id,

                record.created_at,

                record.vehicle,

                record.distance + " km/day",

                record.electricity + " kWh",

                record.lpg + " kg",

                Number(record.travel_emissions).toFixed(2) + " kg",

                Number(record.electricity_emissions).toFixed(2) + " kg",

                Number(record.lpg_emissions).toFixed(2) + " kg",

                Number(record.total_emissions).toFixed(2) + " kg"

            ];


            values.forEach(function(value) {


                const cell = document.createElement("td");


                cell.textContent = value;


                row.appendChild(cell);


            });


            tableBody.appendChild(row);


        });


        message.textContent =

            "Successfully loaded " +
            records.length +
            " saved calculations.";


    } catch (error) {


        tableBody.replaceChildren();


        const row = document.createElement("tr");

        const cell = document.createElement("td");


        cell.colSpan = 10;

        cell.textContent = error.message;


        row.appendChild(cell);

        tableBody.appendChild(row);


        message.textContent = error.message;


    }

}


// REFRESH HISTORY BUTTON

document.getElementById("refreshHistory").addEventListener(

    "click",

    function() {

        loadHistory();

    }

);


// LOAD HISTORY WHEN PAGE OPENS

loadHistory();
