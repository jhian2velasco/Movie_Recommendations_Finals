    const FALLBACK_MOVIES = [
      { title: "Minions", vote_average: 6.4, popularity: 547.488298 },
      { title: "Wonder Woman", vote_average: 7.2, popularity: 294.337037 },
      { title: "Beauty and the Beast", vote_average: 6.8, popularity: 287.253654 },
      { title: "The Shawshank Redemption", vote_average: 8.5, popularity: 136.747729 },
      { title: "The Godfather", vote_average: 8.5, popularity: 120.5 },
      { title: "Pulp Fiction", vote_average: 8.3, popularity: 140.950236 },
      { title: "The Dark Knight", vote_average: 8.2, popularity: 187.32 }
    ];

    function cleanMovies(rows) {
      return (rows || [])
        .map((r) => ({
          title: String(r.title || r.original_title || "Untitled").trim(),
          vote_average: Number(r.vote_average),
          popularity: Number(r.popularity)
        }))
        .filter(
          (r) =>
            r.title &&
            Number.isFinite(r.vote_average) &&
            Number.isFinite(r.popularity)
        );
    }

    function renderScatterPlot(cleaned, usingFallback = false) {
      const countEl = document.getElementById("statMoviesCount");
      if (countEl && !usingFallback) {
        countEl.textContent = cleaned.length.toLocaleString();
      }

      const trace = {
        x: cleaned.map((r) => r.vote_average),
        y: cleaned.map((r) => r.popularity),
        text: cleaned.map((r) => r.title),
        mode: "markers",
        type: "scatter",
        hovertemplate:
          "<b>%{text}</b><br>" +
          "Average Rating: %{x:.1f}<br>" +
          "Popularity Score: %{y:.2f}<extra></extra>",
        marker: {
          size: 7,
          opacity: 0.7
        }
      };

      const layout = {
        autosize: true,
        margin: { t: 24, r: 24, b: 56, l: 64 },
        xaxis: {
          title: { text: "Average Rating" },
          range: [0, 10.2]
        },
        yaxis: {
          title: { text: "Popularity Score" }
        },
        hovermode: "closest"
      };

      Plotly.newPlot("bp-scatterPlotContainer", [trace], layout, {
        responsive: true,
        displaylogo: false
      });
    }

    function renderTopRatedBar(cleaned) {
      const top20 = [...cleaned]
        .sort((a, b) => b.vote_average - a.vote_average)
        .slice(0, 20);

      const trace = {
        x: top20.map((r) => r.title),
        y: top20.map((r) => r.vote_average),
        customdata: top20.map((r) => [r.popularity]),
        type: "bar",
        orientation: "v",
        marker: { color: "#636efa" },
        hovertemplate:
          "title=%{x}<br>" +
          "vote_average=%{y}<br>" +
          "popularity=%{customdata[0]}<extra></extra>"
      };

      const layout = {
        autosize: true,
        title: { text: "Top 20 Highest Rated Movies" },
        margin: { t: 48, r: 24, b: 110, l: 64 },
        xaxis: {
          title: { text: "Movie Title" },
          tickangle: -30
        },
        yaxis: {
          title: { text: "Average Rating" }
        },
        hovermode: "closest"
      };

      Plotly.newPlot("bp-topRatedBarContainer", [trace], layout, {
        responsive: true,
        displaylogo: false
      });
    }

    function renderTopPopularBar(cleaned) {
      const top20 = [...cleaned]
        .sort((a, b) => b.popularity - a.popularity)
        .slice(0, 20);

      const trace = {
        x: top20.map((r) => r.title),
        y: top20.map((r) => r.popularity),
        customdata: top20.map((r) => [r.vote_average]),
        type: "bar",
        orientation: "v",
        marker: { color: "#636efa" },
        hovertemplate:
          "title=%{x}<br>" +
          "popularity=%{y}<br>" +
          "vote_average=%{customdata[0]}<extra></extra>"
      };

      const layout = {
        autosize: true,
        title: { text: "Top 20 Most Popular Movies" },
        margin: { t: 48, r: 24, b: 110, l: 64 },
        xaxis: {
          title: { text: "Movie Title" },
          tickangle: -30
        },
        yaxis: {
          title: { text: "Popularity Score" }
        },
        hovermode: "closest"
      };

      Plotly.newPlot("bp-topPopularBarContainer", [trace], layout, {
        responsive: true,
        displaylogo: false
      });
    }

    function initDashboard() {
      const hasEmbedded =
        typeof EMBEDDED_MOVIES !== "undefined" &&
        Array.isArray(EMBEDDED_MOVIES) &&
        EMBEDDED_MOVIES.length > 0;

      const rows = hasEmbedded ? EMBEDDED_MOVIES : FALLBACK_MOVIES;
      const cleaned = cleanMovies(rows);

      renderScatterPlot(cleaned, !hasEmbedded);
      renderTopRatedBar(cleaned);
      renderTopPopularBar(cleaned);
    }

    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", initDashboard);
    } else {
      initDashboard();
    }
