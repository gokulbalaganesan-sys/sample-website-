
from flask import Flask, render_template_string

app = Flask(__name__)

# Website HTML design
PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>AirWatch - Air Quality Monitoring</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f3f6fb;
            color: #1f2937;
        }

        header {
            background: #123b5d;
            color: white;
            padding: 25px;
            text-align: center;
        }

        header h1 {
            margin: 0 0 8px;
            font-size: 32px;
        }

        main {
            max-width: 1000px;
            margin: 35px auto;
            padding: 0 20px;
        }

        .intro {
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        }

        .cards {
            display: grid;
            grid-template-columns:
                repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-top: 25px;
        }

        .card {
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        }

        .card h3 {
            color: #123b5d;
        }

        .value {
            font-size: 32px;
            font-weight: bold;
            color: #087e8b;
        }

        .note {
            color: #64748b;
            line-height: 1.6;
        }

        footer {
            text-align: center;
            padding: 25px;
            color: #64748b;
        }
    </style>
</head>

<body>

    <header>
        <h1>AirWatch</h1>
        <p>Air Quality Monitoring System</p>
    </header>

    <main>

        <section class="intro">
            <h2>Welcome to AirWatch</h2>

            <p class="note">
                Monitor neighborhood air quality and identify
                potential pollution hotspots.
            </p>
        </section>

        <section class="cards">

            <div class="card">
                <h3>Air Quality Index</h3>
                <div class="value">--</div>
                <p class="note">
                    Air quality readings will appear here.
                </p>
            </div>

            <div class="card">
                <h3>Neighborhoods</h3>
                <div class="value">--</div>
                <p class="note">
                    Neighborhood information will appear here.
                </p>
            </div>

            <div class="card">
                <h3>Pollution Hotspots</h3>
                <div class="value">--</div>
                <p class="note">
                    Hotspot detection results will appear here.
                </p>
            </div>

        </section>

    </main>

    <footer>
        AirWatch Air Quality Monitoring Project
    </footer>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(PAGE)


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
