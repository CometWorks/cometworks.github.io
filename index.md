---
layout: default
title: Space Engineers tools
stats: true
---
{% assign s = site.data.plugins.summary %}
<section class="hero" aria-labelledby="hero-title">
  <div class="hero-copy">
    <span class="category">OPEN SOURCE · SPACE ENGINEERS</span>
    <h1 id="hero-title">Tools for Space Engineers</h1>
    <p class="hero-lead">Plugin loaders for players, and server tools that take you from a single dedicated server to a whole cluster. All of it is free and open source.</p>
    <div class="hero-actions">
      <a class="button primary" href="{{ '/plugins/' | relative_url }}">Browse plugins</a>
      <a class="button" href="{{ '/cluster/' | relative_url }}">Explore clustering</a>
    </div>
  </div>
  {% if s.has_stats %}
  <aside class="hero-panel" aria-labelledby="live-title">
    <span class="category" id="live-title">LIVE FROM PULSAR</span>
    <p class="hero-figure">{{ s.display.installs }}</p>
    <p class="hero-figure-label">active plugin installs over the last 60 days</p>
    <dl class="mini-kpis">
      <div><dt>Plugins and mods</dt><dd>{{ s.display.entries }}</dd></div>
      <div><dt>Authors</dt><dd>{{ s.display.authors }}</dd></div>
      <div><dt>Votes cast</dt><dd>{{ s.display.votes }}</dd></div>
      <div><dt>Positive votes</dt><dd>{{ s.display.approval }}%</dd></div>
    </dl>
    <a class="panel-link" href="{{ '/stats/' | relative_url }}">See all statistics <span aria-hidden="true">→</span></a>
  </aside>
  {% endif %}
</section>

<section class="section" aria-labelledby="solutions-title">
  <div class="section-heading"><h2 id="solutions-title">What we build</h2></div>
  <div class="solution-groups">
    <div class="solution-group">
      <p class="group-label">For players</p>
      <article class="product-card"><span class="category">CLIENT</span><h3>Pulsar</h3><p>Plugin loader for the Space Engineers game client. Pick community plugins from an in-game list and customize your game.</p><a class="card-link" href="https://github.com/SpaceGT/Pulsar">Pulsar on GitHub <span aria-hidden="true">↗</span></a></article>
    </div>
    <div class="solution-group">
      <p class="group-label">For server owners</p>
      <div class="product-grid">
        <article class="product-card"><span class="category">DEDICATED SERVER</span><h3>Magnetar</h3><p>Server loader with command-line plugin support. Host without a UI or build your own orchestration.</p><a class="card-link" href="https://github.com/CometWorks/magnetar">Magnetar on GitHub <span aria-hidden="true">↗</span></a></article>
        <article class="product-card"><span class="category">CONTROL PLANE</span><h3>Quasar</h3><p>A web control panel that installs, runs and updates your Magnetar servers.</p><a class="card-link" href="https://github.com/CometWorks/quasar">Quasar on GitHub <span aria-hidden="true">↗</span></a></article>
        <article class="product-card"><span class="category">CLUSTERING</span><h3>Cluster</h3><p>Run one world across many dedicated servers. Players see one server, and Quasar deploys and manages the rest.</p><a class="card-link" href="{{ '/cluster/' | relative_url }}">How the cluster works <span aria-hidden="true">→</span></a></article>
      </div>
    </div>
  </div>
</section>

{% if s.has_stats %}
<section class="section" aria-labelledby="popular-title">
  <div class="section-heading"><h2 id="popular-title">Popular right now</h2><a href="{{ '/stats/' | relative_url }}">All statistics <span aria-hidden="true">→</span></a></div>
  <div class="stats-band">
    <article class="chart-card">
      <h3>Most used Space Engineers 1 plugins</h3>
      <p class="chart-sub">Players in the last 60 days</p>
      {% include stats/bar-list.html rows=s.top.se1 limit=8 unit="players" label="Most used Space Engineers 1 plugins, by players in the last 60 days" %}
    </article>
    <article class="chart-card">
      <h3>Highest rated</h3>
      <p class="chart-sub">Out of 5 stars, once a plugin has 50 votes</p>
      <ol class="rated-list">
      {% for r in s.best_rated limit: 6 %}<li><span class="rated-name">{{ r.name | escape }}</span><span class="rated-score"><span class="star" aria-hidden="true">★</span> {{ r.stars }}</span><span class="rated-meta">{{ r.approval }}% positive · {{ r.votes }} votes · {{ r.author | escape }}</span></li>{% endfor %}
      </ol>
    </article>
  </div>
  {% include stats/stamp.html %}
  <p class="privacy-note"><strong>Your data in Pulsar.</strong> Pulsar only uploads anything after you agree to it in game. It identifies you by a hash of your Steam ID, never the ID itself, and sends just your enabled plugins and your votes. You can withdraw at any time, or start the game with <code>-noStats</code>. <a href="{{ '/stats/#upload-title' | relative_url }}">What Pulsar uploads <span aria-hidden="true">→</span></a></p>
</section>
{% endif %}

<div class="home-resources">
  <section class="section" aria-labelledby="plugins-title">
    <div class="section-heading"><h2 id="plugins-title">Plugins and mods</h2><a href="{{ '/plugins/' | relative_url }}">Full catalogue <span aria-hidden="true">→</span></a></div>
    <div class="quick-hubs">{% for h in site.data.plugins.hubs %}<a href="{{ '/plugins/' | append: h.key | append: '/' | relative_url }}"><strong>{{ h.title }} <span aria-hidden="true">→</span></strong><span>{{ h.loader }} · {{ h.plugins.size }} plugin{% if h.plugins.size != 1 %}s{% endif %}{% if h.mods.size > 0 %} · {{ h.mods.size }} mod{% if h.mods.size != 1 %}s{% endif %}{% endif %}</span></a>{% endfor %}</div>
    <p class="data-stamp">Refreshed {{ site.data.plugins.generated }}</p>
  </section>
  <section class="section runtime-section" aria-labelledby="support-title"><div class="section-heading"><h2 id="support-title">OS &amp; runtime support</h2></div><dl class="platform-list"><div><dt>Linux</dt><dd>.NET 10</dd></div><div><dt>Windows</dt><dd>.NET 10<br>.NET Framework 4.8</dd></div></dl><p class="data-stamp">Check the catalogue for each plugin’s supported platform and loader flavor.</p></section>
</div>

<section class="section" aria-labelledby="developers-title">
  <div class="section-heading"><h2 id="developers-title">For plugin developers</h2></div>
  <div class="product-grid">
    <article class="product-card"><span class="category">SKILLS</span><h3>Agent skills</h3><p>Skills that teach coding agents how Space Engineers plugins, mods and scripts work, with searchable game code.</p><a class="card-link" href="https://github.com/CometWorks/skills">Skills on GitHub <span aria-hidden="true">↗</span></a></article>
    <article class="product-card"><span class="category">GUIDE</span><h3>Develop a new plugin</h3><p>Pick a template, develop by hand or with a coding agent, then review your plugin and register it on the hubs.</p><a class="card-link" href="{{ '/new-plugin/' | relative_url }}">How to develop a new plugin <span aria-hidden="true">→</span></a></article>
    <article class="product-card"><span class="category">GUIDE</span><h3>Improve an existing plugin</h3><p>Add a feature to an existing plugin with a coding agent, test your fork in Pulsar and contribute it back.</p><a class="card-link" href="{{ '/improve-plugin/' | relative_url }}">How to improve an existing plugin <span aria-hidden="true">→</span></a></article>
  </div>
</section>
