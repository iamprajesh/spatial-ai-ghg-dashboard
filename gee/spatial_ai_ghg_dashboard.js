var CONFIG = {
  canadaView: ee.Geometry.Rectangle([-141.0, 41.0, -52.0, 84.0], null, false),
  years: [2019, 2020, 2021, 2022, 2023, 2024, 2025],
  comparisonYears: [2019, 2020, 2021, 2022, 2023, 2024, 2025],
  analysisScale: 1000,
  farmSearchRadiusMeters: 5000,
  assets: {
    farms:                  'projects/ee-iamprajesh17/assets/spatial_ai_ghg/farms_named',
    aafcMask:               'projects/ee-iamprajesh17/assets/spatial_ai_ghg/aafc_agriculture_mask',
    hotspots:               'projects/ee-iamprajesh17/assets/spatial_ai_ghg/hotspots_gi_star',
    tier3Classification2025:'projects/ee-iamprajesh17/assets/spatial_ai_ghg/tier3_classification_2025',
    tier3Score2025:         'projects/ee-iamprajesh17/assets/spatial_ai_ghg/tier3_score_2025',
    nationalSummary:        'projects/ee-iamprajesh17/assets/spatial_ai_ghg/national_summary',
    regionalSummary:        'projects/ee-iamprajesh17/assets/spatial_ai_ghg/regional_summary',
    driverSummary:          'projects/ee-iamprajesh17/assets/spatial_ai_ghg/driver_regional_summary',
    hotspotPriorities:      'projects/ee-iamprajesh17/assets/spatial_ai_ghg/hotspot_priorities',
    tier3Summary:           'projects/ee-iamprajesh17/assets/spatial_ai_ghg/tier3_regional_summary'
  },
  imagePatterns: {
    ghg:    'projects/ee-iamprajesh17/assets/spatial_ai_ghg/emission_{year}',
    ndvi:   'projects/ee-iamprajesh17/assets/spatial_ai_ghg/ndvi_{year}',
    temp:   'projects/ee-iamprajesh17/assets/spatial_ai_ghg/temp_{year}',
    precip: 'projects/ee-iamprajesh17/assets/spatial_ai_ghg/precip_{year}',
    sm:     'projects/ee-iamprajesh17/assets/spatial_ai_ghg/sm_{year}'
  },
  farmFields: {
    name:          'facility_name',
    type:          'farm_type',
    province:      'province',
    priority:      'priority',
    emissionClass: 'emission_class',
    trajectory:    'emission_trajectory',
    dominantDriver:'dominant_driver',
    meanEmission:  'mean_emission_kg_ha_yr'
  },
  vis: {
    ghg:            { min: 150,  max: 410,  palette: ['#1f4e79','#66c2a5','#ffe08a','#f47c48','#8c1d18'] },
    ndvi:           { min: 0.1,  max: 0.9,  palette: ['#8c510a','#d8b365','#f6e8c3','#5ab66f','#1b7837'] },
    temp:           { min: -5,   max: 30,   palette: ['#313695','#74add1','#ffffbf','#f46d43','#a50026'] },
    precip:         { min: 20,   max: 220,  palette: ['#8c510a','#d8b365','#f6e8c3','#80cdc1','#35978f','#01665e'] },
    sm:             { min: 0.08, max: 0.38, palette: ['#7f3b08','#b35806','#f1a340','#f7f7f7','#74add1','#2166ac'] },
    hotspots:       { min: -43,  max: -40,  palette: ['#4d004b','#810f7c','#88419d','#8c6bb1','#bfd3e6'] },
    crops:          { min: 0,    max: 1,    palette: ['#d1fa5a'] },
    benchmark:      { min: 1,    max: 3,    palette: ['#2a9d8f','#e9c46a','#d62828'] },
    benchmarkScore: { min: 0,    max: 100,  palette: ['#d62828','#f4a261','#e9c46a','#90be6d','#2a9d8f'] },
    precipCondition:{ min: 1,    max: 3,    palette: ['#d73027','#fee08b','#4575b4'] },
    smCondition:    { min: 1,    max: 5,    palette: ['#8c510a','#bf812d','#dfc27d','#80cdc1','#01665e'] },
    tempCondition:  { min: 1,    max: 5,    palette: ['#2c7bb6','#74add1','#ffffbf','#fdae61','#d7191c'] },
    ndviCondition:  { min: 1,    max: 4,    palette: ['#8c510a','#dfc27d','#80cdc1','#018571'] }
  }
};

var REGION_SPECS = [
  {id: 1,  name: 'BC:Fraser Valley',             bounds: [-123.0, 49.0, -121.5, 49.5]},
  {id: 2,  name: 'BC:Vancouver Island',          bounds: [-125.3, 48.3, -123.4, 50.0]},
  {id: 3,  name: 'Alberta:Central',              bounds: [-114.5, 51.0, -112.5, 53.0]},
  {id: 4,  name: 'Alberta:Southern',             bounds: [-114.0, 49.5, -112.0, 51.0]},
  {id: 5,  name: 'Saskatchewan:Central',         bounds: [-107.0, 50.5, -104.0, 52.5]},
  {id: 6,  name: 'Manitoba:Interlake',           bounds: [ -98.0, 50.0,  -96.0, 52.0]},
  {id: 7,  name: 'Manitoba:Eastern',             bounds: [ -97.5, 49.0,  -95.5, 50.5]},
  {id: 8,  name: 'Ontario:Southern',             bounds: [ -83.0, 42.0,  -79.0, 44.5]},
  {id: 9,  name: 'Ontario:Eastern',              bounds: [ -78.0, 43.5,  -74.5, 45.5]},
  {id: 10, name: 'Quebec:St Lawrence Valley',    bounds: [ -73.0, 45.0,  -70.0, 47.5]},
  {id: 11, name: 'Quebec:Eastern Townships',     bounds: [ -72.5, 45.0,  -70.5, 46.0]},
  {id: 12, name: 'New Brunswick:Central',        bounds: [ -67.5, 45.5,  -65.5, 47.0]},
  {id: 13, name: 'Nova Scotia:Annapolis Valley', bounds: [ -65.5, 44.5,  -64.0, 45.5]},
  {id: 14, name: 'PEI:Central',                  bounds: [ -63.5, 46.0,  -62.5, 46.5]}
];

// ── Asset FeatureCollections ───────────────────────────────────────────────
var nationalSummaryFC   = ee.FeatureCollection(CONFIG.assets.nationalSummary);
var regionalSummaryFC   = ee.FeatureCollection(CONFIG.assets.regionalSummary);
var driverSummaryFC     = ee.FeatureCollection(CONFIG.assets.driverSummary);
var hotspotPrioritiesFC = ee.FeatureCollection(CONFIG.assets.hotspotPriorities);
var tier3SummaryFC      = ee.FeatureCollection(CONFIG.assets.tier3Summary);

// ── Client-side data arrays (populated via evaluate) ──────────────────────
var NATIONAL_SUMMARY        = [];
var REGIONAL_SUMMARY        = [];
var DRIVER_REGIONAL_SUMMARY = [];
var HOTSPOT_PRIORITIES      = [];
var TIER3_REGIONAL_SUMMARY  = [];

var loadingStatus = {
  national: false, regional: false,
  driver:   false, hotspot:  false, tier3: false
};

var loadingLabels = {};
var startupStatusPanel;
var appStatusLabel;

function showStartupLoading() {
  startupStatusPanel = ui.Panel({
    style: {
      width: '360px', padding: '16px', backgroundColor: 'rgba(255,255,255,0.96)',
      border: '1px solid #cbd5e1', margin: '60px auto 0 auto'
    }
  });
  startupStatusPanel.add(ui.Label('Spatial-AI GHG Decision Support Dashboard', {
    fontSize: '18px', fontWeight: 'bold', color: '#102a43', margin: '0 0 8px 0'
  }));
  startupStatusPanel.add(ui.Label('Loading dashboard data...', {
    fontSize: '12px', color: '#486581', margin: '0 0 10px 0'
  }));
  [
    ['national', 'Loading national summary...'],
    ['regional', 'Loading regional benchmarks...'],
    ['driver', 'Loading regional driver attribution...'],
    ['hotspot', 'Loading hotspot priorities...'],
    ['tier3', 'Loading Tier 3 benchmark summaries...']
  ].forEach(function(item) {
    loadingLabels[item[0]] = ui.Label(item[1], {
      fontSize: '12px', color: '#64748b', margin: '0 0 4px 0'
    });
    startupStatusPanel.add(loadingLabels[item[0]]);
  });
  ui.root.clear();
  ui.root.add(startupStatusPanel);
}

function setLoadingStatus(key, message, isError) {
  if (loadingLabels[key]) {
    loadingLabels[key].setValue((isError ? 'Error: ' : 'Ready: ') + message);
    loadingLabels[key].style().set('color', isError ? '#d62828' : '#2a9d8f');
  }
  if (appStatusLabel) {
    appStatusLabel.setValue(isError ? '● Loading Issue' : '● Dashboard Ready');
    appStatusLabel.style().set({
      color: isError ? '#EF4444' : '#10B981',
      backgroundColor: isError ? '#FEF2F2' : '#ECFDF5'
    });
  }
}

// ── Data loader ────────────────────────────────────────────────────────────
function loadSummaryData(callback) {
  // Build id→name lookup to patch region_name when GEE drops the string
  // column during CSV upload (a known GEE table-asset limitation).
  var regionNameById = {};
  REGION_SPECS.forEach(function(s) { regionNameById[s.id] = s.name; });

  function patchRegionName(row) {
    if (!row.region_name && row.region_id) {
      row.region_name = regionNameById[parseInt(row.region_id)] || null;
    }
    return row;
  }

  nationalSummaryFC.toList(100).map(function (f) {
  return ee.Feature(f).toDictionary();
}).evaluate(function (data) {
  NATIONAL_SUMMARY = (data || []).map(function (r) {
    r.year = parseInt(r.year);
    return r;
  }).sort(function (a, b) {
    return a.year - b.year;
  });
  loadingStatus.national = true;
  setLoadingStatus('national', 'National summary loaded');
  checkAllLoaded(callback);
}, function(err) {
  setLoadingStatus('national', String(err), true);
});

  regionalSummaryFC.toList(200).map(function (f) {
  return ee.Feature(f).toDictionary();
}).evaluate(function (data) {
  REGIONAL_SUMMARY = (data || []).map(function (r) {
    r.year = parseInt(r.year);
    return patchRegionName(r);
  }).sort(function (a, b) {
    return a.year - b.year;
  });
  loadingStatus.regional = true;
  setLoadingStatus('regional', 'Regional benchmarks loaded');
  checkAllLoaded(callback);
}, function(err) {
  setLoadingStatus('regional', String(err), true);
});

  driverSummaryFC.toList(20).map(function (f) {
  return ee.Feature(f).toDictionary();
}).evaluate(function (data) {
  DRIVER_REGIONAL_SUMMARY = (data || []).map(patchRegionName);
  loadingStatus.driver = true;
  setLoadingStatus('driver', 'Driver attribution loaded');
  checkAllLoaded(callback);
}, function(err) {
  setLoadingStatus('driver', String(err), true);
});

  hotspotPrioritiesFC.toList(10).map(function (f) {
  return ee.Feature(f).toDictionary();
}).evaluate(function (data) {
  HOTSPOT_PRIORITIES = data || [];
  loadingStatus.hotspot = true;
  setLoadingStatus('hotspot', 'Hotspot priorities loaded');
  checkAllLoaded(callback);
}, function(err) {
  setLoadingStatus('hotspot', String(err), true);
});

  // Load tier3 directly — the previous aggregate_array('region_name') pre-check
  // threw "No features contain non-null values of region_name" whenever the
  // GEE CSV asset silently dropped the string column.  Patch from REGION_SPECS.
  tier3SummaryFC.toList(100).map(function (f) {
  return ee.Feature(f).toDictionary();
}).evaluate(function (data) {
  TIER3_REGIONAL_SUMMARY = (data || []).map(function (r) {
    if (r.year)
      r.year = parseInt(r.year);
    return patchRegionName(r);
  }).sort(function (a, b) {
    return (a.year || 0) - (b.year || 0);
  });
  loadingStatus.tier3 = true;
  setLoadingStatus('tier3', 'Tier 3 benchmark summaries loaded');
  checkAllLoaded(callback);
}, function(err) {
  setLoadingStatus('tier3', String(err), true);
});
}

function checkAllLoaded(callback) {
  if (loadingStatus.national && loadingStatus.regional &&
      loadingStatus.driver   && loadingStatus.hotspot  && loadingStatus.tier3) {
    setLoadingStatus('tier3', 'Dashboard ready');
    if (callback) callback();
  }
}

// Start loading; dashboard UI is built inside initializeDashboard once ready.
showStartupLoading();
loadSummaryData(initializeDashboard);

// ── Image helpers ──────────────────────────────────────────────────────────
// year must be a plain JS number so String(year) produces "2019", not "[object Object]".
function imageFromPattern(pattern, year, bandName) {
  return ee.Image(pattern.replace('{year}', String(year))).rename(bandName);
}

// ── Region geometry (synthesised from REGION_SPECS; no asset dependency) ──
var regions = ee.FeatureCollection(REGION_SPECS.map(function(spec) {
  return ee.Feature(
    ee.Geometry.Rectangle(spec.bounds, null, false),
    {region_id: spec.id, region_name: spec.name}
  );
}));

// ── Raster assets ──────────────────────────────────────────────────────────
var farms                = ee.FeatureCollection(CONFIG.assets.farms);
var aafcMask             = ee.Image(CONFIG.assets.aafcMask).rename('crop_mask');
var hotspots             = ee.Image(CONFIG.assets.hotspots).rename('hotspot_score');
var tier3Classification2025 = ee.Image(CONFIG.assets.tier3Classification2025).rename('tier3_class');
var tier3Score2025       = ee.Image(CONFIG.assets.tier3Score2025).rename('tier3_score').unmask(0);

var BENCHMARK_THRESHOLDS = {green: 235.90868, red: 303.18542};

// ── Annual image stack ─────────────────────────────────────────────────────
function getAnnualStack(year) {
  var ghg    = imageFromPattern(CONFIG.imagePatterns.ghg,    year, 'ghg');
  var ndvi   = imageFromPattern(CONFIG.imagePatterns.ndvi,   year, 'ndvi');
  var temp   = imageFromPattern(CONFIG.imagePatterns.temp,   year, 'temp');
  var precip = imageFromPattern(CONFIG.imagePatterns.precip, year, 'precip');
  var sm     = imageFromPattern(CONFIG.imagePatterns.sm,     year, 'sm');
  return {
    year: year, ghg: ghg, ndvi: ndvi,
    temp: temp, precip: precip, sm: sm,
    stack: ghg.addBands([ndvi, temp, precip, sm])
  };
}

function makeBenchmarkPerformanceLayer(year, ghgImage) {
  var dynamicClass = ghgImage.expression(
    "b('ghg') <= green ? 1 : (b('ghg') <= red ? 2 : 3)",
    {green: BENCHMARK_THRESHOLDS.green, red: BENCHMARK_THRESHOLDS.red}
  ).rename('tier3_class');
  return ee.Image(ee.Algorithms.If(
    ee.Number(year).eq(2025), tier3Classification2025, dynamicClass
  ));
}

function makeBivariateGhGSm(stack) {
  var g = stack.ghg.unitScale(CONFIG.vis.ghg.min, CONFIG.vis.ghg.max).clamp(0, 1);
  var s = stack.sm.unitScale(CONFIG.vis.sm.min,   CONFIG.vis.sm.max).clamp(0, 1);
  return ee.Image.rgb(
    g.multiply(255),
    s.multiply(255),
    ee.Image(255).subtract(g.multiply(150)).subtract(s.multiply(80)).clamp(0, 255)
  ).rename(['vis-red', 'vis-green', 'vis-blue']);
}

function classifyPrecipCondition(stack) {
  return stack.precip.expression(
    "b('precip') < 80 ? 1 : (b('precip') <= 160 ? 2 : 3)"
  ).rename('precip_condition').updateMask(stack.precip.mask());
}

function classifySoilMoistureCondition(stack) {
  return stack.sm.expression(
    "b('sm') < 0.12 ? 1 : (b('sm') < 0.18 ? 2 : (b('sm') <= 0.28 ? 3 : (b('sm') <= 0.36 ? 4 : 5)))"
  ).rename('soil_moisture_condition').updateMask(stack.sm.mask());
}

function classifyTemperatureCondition(stack) {
  return stack.temp.expression(
    "b('temp') < 0 ? 1 : (b('temp') < 8 ? 2 : (b('temp') <= 18 ? 3 : (b('temp') <= 25 ? 4 : 5)))"
  ).rename('temperature_condition').updateMask(stack.temp.mask());
}

function classifyNdviCondition(stack) {
  return stack.ndvi.expression(
    "b('ndvi') < 0.30 ? 1 : (b('ndvi') < 0.50 ? 2 : (b('ndvi') < 0.70 ? 3 : 4))"
  ).rename('ndvi_condition').updateMask(stack.ndvi.mask());
}

// ── Benchmark region features ──────────────────────────────────────────────
function makeRegionalTier3Features(year) {
  var tierRows = TIER3_REGIONAL_SUMMARY.filter(function(r) {
    return Number(r.year) === Number(year) &&
           toNumber(r.region_id) !== null &&
           toNumber(r.score) !== null;
  });
  if (!tierRows || tierRows.length === 0) return ee.FeatureCollection([]);

  var features = tierRows.map(function(row) {
    var regionId = toNumber(row.region_id);
    var spec = REGION_SPECS.filter(function(s) {
      return Number(s.id) === Number(regionId);
    })[0];
    if (!spec) return null;

    var numericKeys = ['year','region_id','mean_emission','intensity_change_pct',
                      'total_area_Mha','green_pct','yellow_pct','red_pct','score',
                      'green_threshold','red_threshold'];
    var props = {};
    Object.keys(row).forEach(function(k) {
      var value = numericKeys.indexOf(k) > -1 ? toNumber(row[k]) : row[k];
      if (value !== null && value !== undefined && value === value) props[k] = value;
    });

    props.region_id = spec.id;
    props.region_name = spec.name;

    var score = Number(props.score);
    var statusClass = score >= 66 ? 1 : (score >= 33 ? 2 : 3);
    var statusLabel = statusClass === 1 ? 'Good' :
      (statusClass === 2 ? 'Watch' : 'Priority Action');

    return ee.Feature(ee.Geometry.Rectangle(spec.bounds, null, false), props).set({
      benchmark_status_class: statusClass,
      benchmark_status_label: statusLabel
    });
  }).filter(function(feature) {
    return feature !== null;
  });

  return ee.FeatureCollection(features);
}

function makeRegionalBenchmarkImage(year, propertyName) {
  var fc = makeRegionalTier3Features(year).filter(ee.Filter.notNull([propertyName]));
  return ee.Image().float().paint(fc, propertyName);
}

// ── Farm layer builder ─────────────────────────────────────────────────────
function getFilteredFarms() {
  var filtered = farms;
  if (farmEmissionSelect && farmEmissionSelect.getValue() !== 'All') {
    filtered = filtered.filter(ee.Filter.eq(CONFIG.farmFields.emissionClass, farmEmissionSelect.getValue()));
  }
  if (farmPrioritySelect && farmPrioritySelect.getValue() !== 'All') {
    filtered = filtered.filter(ee.Filter.eq(CONFIG.farmFields.priority, farmPrioritySelect.getValue()));
  }
  if (farmTrajectorySelect && farmTrajectorySelect.getValue() !== 'All') {
    filtered = filtered.filter(ee.Filter.eq(CONFIG.farmFields.trajectory, farmTrajectorySelect.getValue()));
  }
  return filtered;
}

function addFarmLayers(mapWidget) {
  var filteredFarms = getFilteredFarms();
  [
    {cls: 'High',        color: '#d62828', label: 'High Emission Farms'},
    {cls: 'Medium-High', color: '#f77f00', label: 'Medium-High Emission Farms'},
    {cls: 'Medium-Low',  color: '#fcbf49', label: 'Medium-Low Emission Farms'},
    {cls: 'Low',         color: '#2a9d8f', label: 'Low Emission Farms'}
  ].forEach(function(s) {
    mapWidget.layers().add(ui.Map.Layer(
      filteredFarms.filter(ee.Filter.eq(CONFIG.farmFields.emissionClass, s.cls))
           .style({color: s.color, fillColor: s.color, pointSize: 8, width: 1}),
      {}, s.label, true, 1
    ));
  });
}

// ── Map layer factory ──────────────────────────────────────────────────────
function maskForMapDisplay(image) {
  return image.updateMask(aafcMask.selfMask()).clip(CONFIG.canadaView);
}

function maskForEnvironmentalDisplay(image) {
  return maskForMapDisplay(image);
}

function maskForConditionDisplay(image) {
  return maskForMapDisplay(image).selfMask();
}

function layerFromChoice(choice, stack) {
  if (choice === 'GHG Emissions')
    return ui.Map.Layer(maskForMapDisplay(stack.ghg), CONFIG.vis.ghg, 'GHG Emissions', true, 0.85);
  if (choice === 'NDVI')
    return ui.Map.Layer(maskForEnvironmentalDisplay(stack.ndvi), CONFIG.vis.ndvi, 'NDVI', true, 0.85);
  if (choice === 'Surface Temperature')
    return ui.Map.Layer(maskForEnvironmentalDisplay(stack.temp), CONFIG.vis.temp, 'Surface Temperature', true, 0.85);
  if (choice === 'Precipitation')
    return ui.Map.Layer(maskForEnvironmentalDisplay(stack.precip), CONFIG.vis.precip, 'Precipitation', true, 0.85);
  if (choice === 'Soil Moisture')
    return ui.Map.Layer(maskForEnvironmentalDisplay(stack.sm), CONFIG.vis.sm, 'Soil Moisture', true, 0.85);
  if (choice === 'Precipitation Condition')
    return ui.Map.Layer(
      maskForConditionDisplay(classifyPrecipCondition(stack)), CONFIG.vis.precipCondition,
      'Precipitation Condition', true, 0.85);
  if (choice === 'Soil Moisture Condition')
    return ui.Map.Layer(
      maskForConditionDisplay(classifySoilMoistureCondition(stack)), CONFIG.vis.smCondition,
      'Soil Moisture Condition', true, 0.85);
  if (choice === 'Temperature Condition')
    return ui.Map.Layer(
      maskForConditionDisplay(classifyTemperatureCondition(stack)), CONFIG.vis.tempCondition,
      'Temperature Condition', true, 0.85);
  if (choice === 'NDVI Condition')
    return ui.Map.Layer(
      maskForConditionDisplay(classifyNdviCondition(stack)), CONFIG.vis.ndviCondition,
      'NDVI Condition', true, 0.85);
  if (choice === 'Benchmark Performance')
    return ui.Map.Layer(
      makeBenchmarkPerformanceLayer(stack.year, stack.ghg).selfMask(),
      CONFIG.vis.benchmark, 'Benchmark Performance (Pixel)', true, 0.85);
  if (choice === 'Regional Benchmark Status')
    return ui.Map.Layer(
      makeRegionalBenchmarkImage(stack.year, 'benchmark_status_class').selfMask(),
      CONFIG.vis.benchmark, 'Regional Benchmark Status', true, 0.8);
  if (choice === 'Regional Benchmark Score')
    return ui.Map.Layer(
      makeRegionalBenchmarkImage(stack.year, 'score').selfMask(),
      CONFIG.vis.benchmarkScore, 'Regional Benchmark Score', true, 0.8);
  if (choice === 'Benchmark Score (2025)')
    return ui.Map.Layer(
      maskForMapDisplay(tier3Score2025), CONFIG.vis.benchmarkScore, 'Pixel Benchmark Score (2025)', true, 0.85);
  return ui.Map.Layer(maskForEnvironmentalDisplay(makeBivariateGhGSm(stack)), {}, 'Bivariate GHG x SM', true, 0.85);
}

// ── UI helpers ─────────────────────────────────────────────────────────────
function labelStyle(size, weight, color) {
  return {
    fontSize:   size   || '12px',
    fontWeight: weight || 'normal',
    color:      color  || '#1f2937',
    margin: '0 0 6px 0'
  };
}

function panelCard() {
  return ui.Panel({
    style: {
      backgroundColor: 'rgba(255,255,255,0.95)',
      padding: '10px', margin: '0 0 8px 0',
      border: '1px solid #dbe3ea', width: '100%'
    }
  });
}

function toNumber(v) {
  if (v === null || v === undefined || v === '') return null;
  var n = Number(v);
  return isNaN(n) ? null : n;
}

function makeKpi(title, value, subtitle) {
  var text = String(title + ' ' + value + ' ' + (subtitle || '')).toLowerCase();
  var accent = '#38BDF8';
  if (text.indexOf('good') > -1 || text.indexOf('green') > -1) accent = '#10B981';
  if (text.indexOf('watch') > -1) accent = '#F59E0B';
  if (text.indexOf('priority') > -1 || text.indexOf('red') > -1) accent = '#EF4444';
  return ui.Panel([
    ui.Panel(null, null, {height: '4px', backgroundColor: accent, margin: '0 0 8px 0'}),
    ui.Label(value, {
      fontSize: '30px', fontWeight: 'bold', color: '#FFFFFF',
      backgroundColor: '#1E293B', margin: '0 0 2px 0'
    }),
    ui.Label(title, {
      fontSize: '11px', fontWeight: 'bold', color: '#CBD5E1',
      backgroundColor: '#1E293B', margin: '0 0 4px 0'
    }),
    ui.Label(subtitle || '', {
      fontSize: '9px', color: '#94A3B8',
      backgroundColor: '#1E293B', margin: '0'
    })
  ], null, {
    backgroundColor: '#1E293B', border: '1px solid #334155',
    padding: '10px', margin: '0 5px 6px 0', width: '31%'
  });
}

function makeLegend(title, palette, min, max) {
  var legend = panelCard();
  legend.add(ui.Label(title, labelStyle('13px', 'bold')));
  legend.add(ui.Thumbnail({
    image: ee.Image.pixelLonLat().select('longitude'),
    params: {bbox: [0,0,1,0.1], dimensions: '240x14', format: 'png', min: 0, max: 1, palette: palette},
    style: {stretch: 'horizontal', margin: '6px 0'}
  }));
  legend.add(ui.Panel([
    ui.Label(String(min), {margin: '0'}),
    ui.Label(String(max), {margin: '0', textAlign: 'right', stretch: 'horizontal'})
  ], ui.Panel.Layout.flow('horizontal')));
  return legend;
}

function makeCategoricalLegend(title, entries) {
  var legend = panelCard();
  legend.add(ui.Label(title, labelStyle('13px', 'bold')));
  entries.forEach(function(e) {
    legend.add(ui.Panel([
      ui.Label('', {backgroundColor: e.color, padding: '8px',
                   margin: '0 8px 0 0', border: '1px solid #cbd5e1'}),
      ui.Label(e.label,    labelStyle('12px', 'bold')),
      ui.Label(e.note || '', labelStyle('11px', 'normal', '#64748b'))
    ], ui.Panel.Layout.flow('horizontal')));
  });
  return legend;
}

function getLegendSpec(choice) {
  var specs = {
    'GHG Emissions': {
      type: 'continuous', title: 'GHG Emissions', unit: 'kg CO2e/ha/yr',
      labels: ['Low', 'Moderate', 'High'], vis: CONFIG.vis.ghg
    },
    'NDVI': {
      type: 'continuous', title: 'NDVI', unit: 'index',
      labels: ['Poor', 'Moderate', 'Healthy'], vis: CONFIG.vis.ndvi
    },
    'Surface Temperature': {
      type: 'continuous', title: 'Temperature', unit: 'C',
      labels: ['Cold', 'Normal', 'Hot'], vis: CONFIG.vis.temp
    },
    'Precipitation': {
      type: 'continuous', title: 'Precipitation', unit: 'mm',
      labels: ['Dry', 'Normal', 'Wet'], vis: CONFIG.vis.precip
    },
    'Soil Moisture': {
      type: 'continuous', title: 'Soil Moisture', unit: 'm3/m3',
      labels: ['Very Dry', 'Normal', 'Wet'], vis: CONFIG.vis.sm
    },
    'Regional Benchmark Score': {
      type: 'continuous', title: 'Regional Score', unit: '0-100',
      labels: ['Priority', 'Watch', 'Good'], vis: CONFIG.vis.benchmarkScore
    },
    'Benchmark Score (2025)': {
      type: 'continuous', title: 'Pixel Score 2025', unit: '0-100',
      labels: ['Priority', 'Watch', 'Good'], vis: CONFIG.vis.benchmarkScore
    },
    'Benchmark Performance': {
      type: 'categorical', title: 'Benchmark', entries: [
        {color: '#2a9d8f', label: 'Good'},
        {color: '#e9c46a', label: 'Watch'},
        {color: '#d62828', label: 'Priority Action'}
      ]
    },
    'Regional Benchmark Status': {
      type: 'categorical', title: 'Regional Benchmark', entries: [
        {color: '#2a9d8f', label: 'Good'},
        {color: '#e9c46a', label: 'Watch'},
        {color: '#d62828', label: 'Priority Action'}
      ]
    },
    'Precipitation Condition': {
      type: 'categorical', title: 'Precipitation Condition', entries: [
        {color: '#d73027', label: 'Dry'},
        {color: '#fee08b', label: 'Normal'},
        {color: '#4575b4', label: 'Wet'}
      ]
    },
    'Soil Moisture Condition': {
      type: 'categorical', title: 'Soil Moisture Condition', entries: [
        {color: '#8c510a', label: 'Very Dry'},
        {color: '#bf812d', label: 'Dry'},
        {color: '#dfc27d', label: 'Normal'},
        {color: '#80cdc1', label: 'Wet'},
        {color: '#01665e', label: 'Very Wet'}
      ]
    },
    'Temperature Condition': {
      type: 'categorical', title: 'Temperature Condition', entries: [
        {color: '#2c7bb6', label: 'Very Cold'},
        {color: '#74add1', label: 'Cold'},
        {color: '#ffffbf', label: 'Normal'},
        {color: '#fdae61', label: 'Warm'},
        {color: '#d7191c', label: 'Hot'}
      ]
    },
    'NDVI Condition': {
      type: 'categorical', title: 'NDVI Condition', entries: [
        {color: '#8c510a', label: 'Poor'},
        {color: '#dfc27d', label: 'Moderate'},
        {color: '#80cdc1', label: 'Healthy'},
        {color: '#018571', label: 'Excellent'}
      ]
    },
    'Bivariate GHG x SM': {
      type: 'categorical', title: 'Bivariate GHG x Soil Moisture', entries: [
        {color: '#2f4f8f', label: 'Lower GHG / drier'},
        {color: '#8f8f70', label: 'Mixed'},
        {color: '#ff6f40', label: 'Higher GHG / wetter'}
      ]
    }
  };
  return specs[choice] || specs['GHG Emissions'];
}

function addContinuousLegend(container, spec) {
  var vis = spec.vis;
  container.add(ui.Thumbnail({
    image: ee.Image.pixelLonLat().select('longitude'),
    params: {bbox: [0,0,1,0.1], dimensions: '190x8', format: 'png', min: 0, max: 1, palette: vis.palette},
    style: {stretch: 'horizontal', margin: '2px 0'}
  }));
  container.add(ui.Panel([
    ui.Label(String(vis.min), {fontSize: '9px', margin: '0'}),
    ui.Label(spec.labels[1], {fontSize: '9px', color: '#334155', margin: '0', textAlign: 'center', stretch: 'horizontal'}),
    ui.Label(String(vis.max), {fontSize: '9px', margin: '0', textAlign: 'right'})
  ], ui.Panel.Layout.flow('horizontal')));
  container.add(ui.Panel([
    ui.Label(spec.labels[0], {fontSize: '9px', color: '#475569', margin: '0'}),
    ui.Label(spec.labels[2], {fontSize: '9px', color: '#475569', margin: '0', textAlign: 'right', stretch: 'horizontal'})
  ], ui.Panel.Layout.flow('horizontal')));
}

function addCategoricalLegend(container, spec) {
  spec.entries.forEach(function(e) {
    container.add(ui.Panel([
      ui.Label('', {backgroundColor: e.color, padding: '5px', margin: '0 6px 2px 0', border: '1px solid #94a3b8'}),
      ui.Label(e.label, {fontSize: '9px', color: '#0f172a', margin: '0 0 2px 0'})
    ], ui.Panel.Layout.flow('horizontal')));
  });
}

function addLegendBlock(title, choice) {
  var spec = getLegendSpec(choice);
  var block = ui.Panel({style: {
    backgroundColor: 'rgba(255,255,255,0.96)',
    border: '1px solid #CBD5E1', padding: '6px', margin: '0 0 5px 0'
  }});
  block.add(ui.Label(title.toUpperCase(), {
    fontSize: '8px', fontWeight: 'bold', color: '#64748B', margin: '0'
  }));
  block.add(ui.Label(spec.title, {
    fontSize: '11px', fontWeight: 'bold', color: '#0F172A', margin: '0 0 1px 0'
  }));
  if (spec.unit) {
    block.add(ui.Label(spec.unit, {fontSize: '9px', color: '#64748B', margin: '0 0 1px 0'}));
  }
  if (spec.type === 'continuous') addContinuousLegend(block, spec);
  else addCategoricalLegend(block, spec);
  legendBody.add(block);
}

function renderFloatingLegend() {
  if (!legendBody || !legendToggle) return;
  legendBody.clear();
  if (!legendExpanded) {
    legendToggle.setLabel('Show legend');
    return;
  }
  legendToggle.setLabel('Hide legend');
  addLegendBlock('Left Map', leftLayerSelect.getValue());
  addLegendBlock('Right Map', rightLayerSelect.getValue());
  legendBody.add(ui.Label('Decision classes use fixed visualization thresholds from the current annual raster values.', {
    fontSize: '8px', color: '#64748b', margin: '1px 0 0 0'
  }));
}

// ── Data lookup helpers ────────────────────────────────────────────────────
function nationalRowForYear(year) {
  return NATIONAL_SUMMARY.filter(function(r) {
    return Number(r.year) === Number(year);
  })[0];
}

function regionalRowsForYear(year) {
  return REGIONAL_SUMMARY.filter(function(r) {
    return Number(r.year) === Number(year);
  });
}

function regionDriverRow(regionName) {
  return DRIVER_REGIONAL_SUMMARY.filter(function(r) {
    return r.region_name === regionName;
  })[0];
}

function fcFromClientRows(rows, numericFields) {
  numericFields = numericFields || [];
  return ee.FeatureCollection(rows.map(function(row) {
    var props = {};
    Object.keys(row || {}).forEach(function(k) {
      var value = numericFields.indexOf(k) > -1 ? toNumber(row[k]) : row[k];
      if (value !== null && value !== undefined && value === value) props[k] = value;
    });
    return ee.Feature(null, props);
  }));
}

// ── Panel render functions ─────────────────────────────────────────────────
function renderInsights(year, selectedRegionName) {
  if (!insightsBody) return;
  insightsBody.clear();

  if (!DRIVER_REGIONAL_SUMMARY || DRIVER_REGIONAL_SUMMARY.length === 0) {
    insightsBody.add(ui.Label('Loading regional driver data...', labelStyle('12px', 'normal', '#64748b')));
    return;
  }

  insightsBody.add(ui.Label('Regional Emission Drivers', labelStyle('13px', 'bold')));

  var drivers = DRIVER_REGIONAL_SUMMARY;
  var isSingle = selectedRegionName && selectedRegionName !== 'All Regions';
  if (isSingle) {
    drivers = drivers.filter(function(r) { return r.region_name === selectedRegionName; });
  }
  if (drivers.length === 0) {
    insightsBody.add(ui.Label('No driver data for this selection.', labelStyle('12px')));
    return;
  }

  var showList = drivers.slice()
    .sort(function(a, b) { return (b.climate_pct || 0) - (a.climate_pct || 0); })
    .slice(0, isSingle ? 1 : 5);

  showList.forEach(function(r) {
    var factors = [
      {name: 'NDVI',          val: Number(r.ndvi_importance      || 0), color: '#2a9d8f'},
      {name: 'Temperature',   val: Number(r.temp_importance      || 0), color: '#f4a261'},
      {name: 'Soil Moisture', val: Number(r.sm_importance        || 0), color: '#3a86ff'},
      {name: 'Precipitation', val: Number(r.precip_importance    || 0), color: '#577590'},
      {name: 'Livestock',     val: Number(r.livestock_importance || 0), color: '#6d597a'}
    ].sort(function(a, b) { return b.val - a.val; });

    var cat      = r.driver_category || 'Mixed';
    var catColor = cat.indexOf('Climate') > -1 ? '#457b9d' :
                   cat.indexOf('Management') > -1 ? '#2a9d8f' : '#c99700';
    var ratio    = Number(r.climate_to_management_ratio || 0);

    insightsBody.add(ui.Label(
      (r.region_name || 'Unknown').replace(/_/g, ' '),
      labelStyle('12px', 'bold', '#1f4e79')
    ));

    insightsBody.add(ui.Panel([
      ui.Label(cat, {
        fontSize: '10px', fontWeight: 'bold', color: '#ffffff',
        backgroundColor: catColor, padding: '2px 6px', margin: '0 6px 4px 0'
      }),
      ui.Label(
        'Climate ' + Number(r.climate_pct || 0).toFixed(1) +
        '%   vs   Management ' + Number(r.management_pct || 0).toFixed(1) + '%',
        labelStyle('11px', 'normal', '#374151')
      )
    ], ui.Panel.Layout.flow('horizontal')));

    factors.slice(0, 3).forEach(function(f, i) {
      insightsBody.add(ui.Label(
        (i + 1) + '.  ' + f.name + '  —  ' + f.val.toFixed(1) + '% importance',
        labelStyle('10px', 'normal', f.color)
      ));
    });

    var ratioNote = ratio > 0.6
      ? 'Climate conditions dominate: weather variability (NDVI, temp, precip, SM) is the primary emission control.'
      : ratio > 0.4
      ? 'Co-equal drivers: climate and livestock management contribute roughly equally.'
      : 'Management-dominated: livestock density is the primary lever for emission reduction.';
    insightsBody.add(ui.Label(ratioNote, labelStyle('10px', 'normal', '#64748b')));
    insightsBody.add(ui.Label('', {margin: '0 0 4px 0'}));
  });

  insightsBody.add(ui.Label(
    'Attribution from random-forest importance scores.  ' +
    'Climate group = NDVI + temperature + precipitation + soil moisture.  ' +
    'Management group = livestock density.',
    labelStyle('10px', 'normal', '#94a3b8')
  ));
}

function renderExecutiveBenchmarkSummary(year) {
  if (!benchmarkSummaryBody) return;
  benchmarkSummaryBody.clear();

  var rows = TIER3_REGIONAL_SUMMARY.filter(function(r) {
    return Number(r.year) === Number(year) && toNumber(r.score) !== null;
  });
  var counts = {good: 0, watch: 0, priority: 0};
  var rankedRows = [];

  rows.forEach(function(r) {
    var score = Number(r.score);
    var name = (r.region_name || ('Region ' + r.region_id)).replace(/_/g, ' ');
    rankedRows.push({name: name, score: score});
    if (score >= 66) counts.good++;
    else if (score >= 33) counts.watch++;
    else counts.priority++;
  });

  var dom = 'good';
  if (counts.watch >= counts.good && counts.watch >= counts.priority) dom = 'watch';
  if (counts.priority >= counts.good && counts.priority >= counts.watch) dom = 'priority';

  var theme = {
    good: {card: '#f8fffc', border: '#8fd3be', accent: '#2a9d8f',
      sub: 'Most regions are performing in the Good band.'},
    watch: {card: '#fffaf0', border: '#e9c46a', accent: '#b7791f',
      sub: 'Most regions are in the Watch band and need closer monitoring.'},
    priority: {card: '#fff7f7', border: '#f1aeb5', accent: '#d62828',
      sub: 'Priority Action regions dominate the current year.'}
  }[dom];

  benchmarkSummaryCard.style().set({
    backgroundColor: '#FFFFFF',
    border: '1px solid #dbe3ea'
  });
  benchmarkSummaryTitle.style().set('color', theme.accent);

  benchmarkSummaryBody.add(ui.Panel([
    ui.Label('Selected year', {fontSize: '10px', fontWeight: 'bold', color: '#64748b', margin: '0 8px 0 0'}),
    ui.Label(String(year), {fontSize: '18px', fontWeight: 'bold', color: '#0f172a', margin: '0'})
  ], ui.Panel.Layout.flow('horizontal')));
  benchmarkSummaryBody.add(ui.Label('Benchmark status: ' + (dom === 'good' ? 'Good' : (dom === 'watch' ? 'Watch' : 'Priority Action')),
    labelStyle('12px', 'bold', theme.accent)));
  benchmarkSummaryBody.add(ui.Label(theme.sub, labelStyle('11px', 'normal', '#52606d')));

  var national = nationalRowForYear(year);
  var natScore = national ? Number(national.score || 0) : null;
  if (natScore !== null && !isNaN(natScore)) {
    var scoreColor = natScore >= 66 ? '#10B981' : natScore >= 33 ? '#F59E0B' : '#EF4444';
    benchmarkSummaryBody.add(ui.Panel([
      ui.Label('National benchmark score', {
        fontSize: '10px', fontWeight: 'bold', color: '#64748B', margin: '0', stretch: 'horizontal'
      }),
      ui.Label(natScore.toFixed(1) + ' / 100', {
        fontSize: '16px', fontWeight: 'bold', color: scoreColor, margin: '0', textAlign: 'right'
      })
    ], ui.Panel.Layout.flow('horizontal'), {margin: '0 0 5px 0'}));
    benchmarkSummaryBody.add(ui.Panel([
      ui.Panel(null, null, {
        backgroundColor: scoreColor, height: '12px',
        width: Math.max(8, Math.round(natScore * 2.45)) + 'px', margin: '0'
      })
    ], null, {
      backgroundColor: '#E2E8F0', height: '12px', width: '245px',
      margin: '0 0 10px 0'
    }));
  }

  function counter(label, value, color, bg, note) {
    return ui.Panel([
      ui.Label(label.toUpperCase(), {
        fontSize: '10px', fontWeight: 'bold', color: '#F8FAFC',
        backgroundColor: bg, margin: '0 0 3px 0'
      }),
      ui.Label(String(value), {
        fontSize: '38px', fontWeight: 'bold', color: '#FFFFFF',
        backgroundColor: bg, margin: '0'
      }),
      ui.Label('Regions', {
        fontSize: '10px', color: '#CBD5E1',
        backgroundColor: bg, margin: '0'
      }),
      ui.Label(note, {
        fontSize: '9px', color: '#CBD5E1',
        backgroundColor: bg, margin: '2px 0 0 0'
      })
    ], null, {
      backgroundColor: bg, border: '1px solid ' + color,
      padding: '9px', margin: '0 5px 8px 0', width: '31%'
    });
  }

  benchmarkSummaryBody.add(ui.Panel([
    counter('Good', counts.good, '#10B981', '#064E3B', 'Score >= 66'),
    counter('Watch', counts.watch, '#F59E0B', '#78350F', 'Score 33-65'),
    counter('Priority', counts.priority, '#EF4444', '#7F1D1D', 'Score < 33')
  ], ui.Panel.Layout.flow('horizontal')));

  function rankedList(label, list, accent, background) {
    var section = ui.Panel({style: {
      backgroundColor: background, border: '1px solid ' + accent,
      padding: '7px', margin: '0 0 7px 0'
    }});
    section.add(ui.Label(label, {
      fontSize: '11px', fontWeight: 'bold', color: accent,
      backgroundColor: background, margin: '0 0 5px 0'
    }));
    if (list.length === 0) {
      section.add(ui.Label('No regions available.', labelStyle('10px', 'normal', '#64748b')));
      benchmarkSummaryBody.add(section);
      return;
    }
    list.forEach(function(item, idx) {
      section.add(ui.Panel([
        ui.Label((idx + 1) + '. ' + item.name, {
          fontSize: '10px', color: '#0F172A', backgroundColor: background,
          margin: '0 6px 3px 0', stretch: 'horizontal'
        }),
        ui.Label(item.score.toFixed(0), {
          fontSize: '10px', fontWeight: 'bold', color: '#0F172A',
          backgroundColor: background, margin: '0 0 3px 0', width: '30px', textAlign: 'right'
        })
      ], ui.Panel.Layout.flow('horizontal')));
    });
    benchmarkSummaryBody.add(section);
  }

  rankedRows.sort(function(a, b) { return b.score - a.score; });
  rankedList('Top Regions', rankedRows.slice(0, 3), '#10B981', '#ECFDF5');
  rankedList('Priority Regions', rankedRows.slice().reverse().slice(0, 3), '#EF4444', '#FEF2F2');
  benchmarkSummaryBody.add(ui.Label(
    'Composite score is 0-100. Thresholds are preserved from the existing benchmark calculations.',
    labelStyle('10px', 'normal', '#94a3b8')
  ));
}

function renderBenchmarkSummary(year) {
  renderExecutiveBenchmarkSummary(year);
  return;
  if (!benchmarkSummaryBody) return;
  benchmarkSummaryBody.clear();

  var rows = TIER3_REGIONAL_SUMMARY.filter(function(r) {
    return Number(r.year) === Number(year);
  });

  var counts      = {good: 0, watch: 0, priority: 0};
  var goodRegs    = [], watchRegs = [], priorityRegs = [];

  rows.forEach(function(r) {
    var s    = Number(r.score);
    var name = (r.region_name || ('Region ' + r.region_id)).replace(/_/g, ' ');
    var tag  = name + ' (' + s.toFixed(0) + ')';
    if      (s >= 66) { counts.good++;     goodRegs.push(tag); }
    else if (s >= 33) { counts.watch++;    watchRegs.push(tag); }
    else              { counts.priority++; priorityRegs.push(tag); }
  });

  var dom = 'good';
  if (counts.watch    >= counts.good    && counts.watch    >= counts.priority) dom = 'watch';
  if (counts.priority >= counts.good    && counts.priority >= counts.watch)    dom = 'priority';

  var theme = {
    good:     {card: '#eefaf6', border: '#8fd3be', accent: '#2a9d8f',
               sub: 'System-wide conditions are relatively strong — most regions score ≥ 66.'},
    watch:    {card: '#fff8e8', border: '#e9c46a', accent: '#c99700',
               sub: 'Most regions sit in the watch band (score 33–65) and warrant closer monitoring.'},
    priority: {card: '#fff1f2', border: '#f1aeb5', accent: '#d62828',
               sub: 'Priority-action regions dominate — score < 33 means high-emission area exceeds low-emission area.'}
  }[dom];

  benchmarkSummaryCard.style().set({backgroundColor: theme.card, border: '1px solid ' + theme.border});
  benchmarkSummaryTitle.style().set('color', theme.accent);

  function badge(label, value, color, note) {
    return ui.Panel([
      ui.Label(label,                       labelStyle('11px', 'bold',   '#f8fafc')),
      ui.Label(String(value) + ' regions',  labelStyle('18px', 'bold',   '#ffffff')),
      ui.Label(note,                        labelStyle('10px', 'normal', '#e2e8f0'))
    ], null, {backgroundColor: color, padding: '10px', margin: '0 8px 8px 0', width: '31%'});
  }

  benchmarkSummaryBody.add(ui.Label(
    'Year ' + year + ' benchmark mix across ' + rows.length + ' regions',
    labelStyle('12px', 'bold')));
  benchmarkSummaryBody.add(ui.Label(theme.sub, labelStyle('11px', 'normal', '#52606d')));
  benchmarkSummaryBody.add(ui.Panel([
    badge('Good',            counts.good,     '#2a9d8f', 'Score ≥ 66'),
    badge('Watch',           counts.watch,    '#c99700', 'Score 33–65'),
    badge('Priority Action', counts.priority, '#d62828', 'Score < 33')
  ], ui.Panel.Layout.flow('horizontal')));

  function regionList(icon, label, names, color) {
    if (names.length === 0) return;
    benchmarkSummaryBody.add(ui.Label(icon + ' ' + label, labelStyle('11px', 'bold', color)));
    benchmarkSummaryBody.add(ui.Label(
      names.join('   •   '),
      labelStyle('10px', 'normal', '#374151')
    ));
  }
  regionList('✔', 'Good regions', goodRegs, '#2a9d8f');
  regionList('◑', 'Watch regions', watchRegs, '#c99700');
  regionList('✘', 'Priority Action regions', priorityRegs, '#d62828');

  benchmarkSummaryBody.add(ui.Label(
    'Numbers in parentheses = composite benchmark score (0–100) for that region.  ' +
    'Score = weighted % of agricultural area below the 236 kg/ha/yr green threshold.',
    labelStyle('10px', 'normal', '#94a3b8')
  ));
}

function updateSummaryKpis(year) {
  if (!kpiPanel) return;
  kpiPanel.clear();
  if (kpiFootnoteBody) kpiFootnoteBody.clear();

  if (!NATIONAL_SUMMARY || NATIONAL_SUMMARY.length === 0) {
    kpiPanel.add(ui.Label('Loading KPI data...', labelStyle('12px')));
    return;
  }

  var n = nationalRowForYear(year);
  if (!n) {
    kpiPanel.add(ui.Label('No national data for year ' + year, labelStyle('12px')));
    return;
  }

  var score      = Number(n.score || 0);
  var scoreLabel = score >= 66 ? 'Good' : score >= 33 ? 'Watch' : 'Priority';

  kpiPanel.add(ui.Panel([
    makeKpi('Focus year', String(year), 'Scenario rendered on maps'),
    makeKpi(scoreLabel.toUpperCase(),
      score.toFixed(1),
      'National score | 0-100'),
    makeKpi('Mean intensity',
      Number(n.mean_emission_intensity_kg_ha_yr || 0).toFixed(1),
      'kg CO2e/ha/yr national mean')
  ], ui.Panel.Layout.flow('horizontal')));

  kpiPanel.add(ui.Panel([
    makeKpi('Total emissions',
      Number(n.total_emission_Mt_yr || 0).toFixed(2) + ' Mt/yr',
      'Megatonnes CO2e emitted nationally'),
    makeKpi('Red-zone share',
      Number(n.red_pct || 0).toFixed(1) + '%',
      'Farm area > 303 kg/ha/yr'),
    makeKpi('Green-zone share',
      Number(n.green_pct || 0).toFixed(1) + '%',
      'Farm area <= 236 kg/ha/yr')
  ], ui.Panel.Layout.flow('horizontal')));

  if (false) {
  kpiPanel.add(makeKpi('Focus year',
    String(year), 'Scenario rendered on maps'));
  kpiPanel.add(makeKpi('National score',
    score.toFixed(1) + '  (' + scoreLabel + ')',
    '0–100  |  ≥66 Good  |  33–65 Watch  |  <33 Priority'));
  kpiPanel.add(makeKpi('Mean intensity',
    Number(n.mean_emission_intensity_kg_ha_yr || 0).toFixed(1),
    'kg CO₂e/ha/yr national mean'));
  kpiPanel.add(makeKpi('Total emissions',
    Number(n.total_emission_Mt_yr || 0).toFixed(2) + ' Mt/yr',
    'Megatonnes CO₂e emitted nationally'));
  kpiPanel.add(makeKpi('Red-zone share',
    Number(n.red_pct || 0).toFixed(1) + '%',
    'Farm area > 303 kg/ha/yr (high-emission)'));
  kpiPanel.add(makeKpi('Green-zone share',
    Number(n.green_pct || 0).toFixed(1) + '%',
    'Farm area ≤ 236 kg/ha/yr (low-emission)'));

  }

  if (!kpiFootnoteBody) return;

  kpiFootnoteBody.add(ui.Panel([
    ui.Label('Score scale — ', labelStyle('10px', 'bold', '#5a6b7b')),
    ui.Label('< 33  Priority Action', labelStyle('10px', 'normal', '#d62828')),
    ui.Label('   33–65  Watch',        labelStyle('10px', 'normal', '#c99700')),
    ui.Label('   ≥ 66  Good',          labelStyle('10px', 'normal', '#2a9d8f'))
  ], ui.Panel.Layout.flow('horizontal'), {margin: '0 0 3px 0'}));

  var prevN = nationalRowForYear(year - 1);
  if (prevN) {
    var dScore = score - Number(prevN.score || 0);
    var dEm    = Number(n.total_emission_Mt_yr || 0) - Number(prevN.total_emission_Mt_yr || 0);
    var dRed   = Number(n.red_pct || 0) - Number(prevN.red_pct || 0);
    var tCol   = dScore >= 0 ? '#2a9d8f' : '#d62828';
    kpiFootnoteBody.add(ui.Label(
      'vs ' + (year - 1) + ':  Score ' + (dScore >= 0 ? '▲ +' : '▼ ') + dScore.toFixed(1) +
      ' pts  |  Emissions ' + (dEm >= 0 ? '+' : '') + dEm.toFixed(2) +
      ' Mt/yr  |  Red share ' + (dRed >= 0 ? '+' : '') + dRed.toFixed(1) + ' pp',
      labelStyle('10px', 'normal', tCol)
    ));
  }

  kpiFootnoteBody.add(ui.Label(
    'Thresholds: Green ≤ 235.9 kg/ha/yr  |  Red > 303.2 kg/ha/yr.  ' +
    'Score = weighted % of agricultural area in the green band.',
    labelStyle('10px', 'normal', '#94a3b8')
  ));
}

function renderBenchmarkPanels(year, selectedRegionName) {
  if (!benchmarkBody || !hotspotBody) return;

  if (!NATIONAL_SUMMARY        || NATIONAL_SUMMARY.length === 0 ||
      !REGIONAL_SUMMARY        || REGIONAL_SUMMARY.length === 0 ||
      !TIER3_REGIONAL_SUMMARY  || TIER3_REGIONAL_SUMMARY.length === 0) {
    benchmarkBody.clear();
    benchmarkBody.add(ui.Label('Loading benchmark data...', labelStyle('12px', 'normal', '#64748b')));
    return;
  }

  benchmarkBody.clear();
  hotspotBody.clear();

  var national = nationalRowForYear(year);
  if (!national) {
    benchmarkBody.add(ui.Label('No national data for year ' + year, labelStyle('12px')));
    return;
  }

  // ── National charts always rendered ───────────────────────────────────────
  var nationalFc = fcFromClientRows(NATIONAL_SUMMARY, [
    'year', 'total_emission_Mt_yr', 'mean_emission_intensity_kg_ha_yr',
    'green_pct', 'yellow_pct', 'red_pct', 'score'
  ]);

  benchmarkBody.add(ui.Label('Benchmark Storyline', labelStyle('13px', 'bold')));

  var natScore = Number(national.score || 0);
  var natLabel = natScore >= 66 ? 'Good' : natScore >= 33 ? 'Watch' : 'Priority Action';
  var natColor = natScore >= 66 ? '#2a9d8f' : natScore >= 33 ? '#c99700' : '#d62828';
  benchmarkBody.add(ui.Panel([
    ui.Label('Score: ' + natScore.toFixed(1), labelStyle('12px', 'bold', natColor)),
    ui.Label('  (' + natLabel + ')  |  ', labelStyle('12px', 'normal', natColor)),
    ui.Label(
      Number(national.total_emission_Mt_yr).toFixed(2) + ' Mt/yr  |  ' +
      Number(national.mean_emission_intensity_kg_ha_yr || 0).toFixed(1) + ' kg/ha/yr  |  CV ' +
      Number(national.coefficient_of_variation_pct || 0).toFixed(1) + '%',
      labelStyle('12px')
    )
  ], ui.Panel.Layout.flow('horizontal'), {margin: '0 0 4px 0'}));

  var prevNat = nationalRowForYear(year - 1);
  if (prevNat) {
    var dSc  = natScore - Number(prevNat.score || 0);
    var dEm  = Number(national.total_emission_Mt_yr || 0) - Number(prevNat.total_emission_Mt_yr || 0);
    var tDir = dSc >= 0.5 ? 'improving' : dSc <= -0.5 ? 'declining' : 'stable';
    var tCol = dSc >= 0.5 ? '#2a9d8f' : dSc <= -0.5 ? '#d62828' : '#5f6f7f';
    benchmarkBody.add(ui.Label(
      'vs ' + (year - 1) + ':  Score ' + (dSc >= 0 ? '▲ +' : '▼ ') + dSc.toFixed(1) +
      ' pts (' + tDir + ')  |  Emissions ' + (dEm >= 0 ? '+' : '') + dEm.toFixed(2) + ' Mt/yr',
      labelStyle('11px', 'normal', tCol)
    ));
  }

  benchmarkBody.add(
    ui.Chart.feature.byFeature(nationalFc, 'year',
      ['total_emission_Mt_yr', 'mean_emission_intensity_kg_ha_yr'])
      .setChartType('LineChart')
      .setOptions({
        title: 'National emissions and intensity trajectory',
        colors: ['#8c1d18', '#1f4e79'], lineWidth: 3, pointSize: 5,
        series: {0: {targetAxisIndex: 0}, 1: {targetAxisIndex: 1}},
        vAxes: {0: {title: 'Total emissions (Mt/yr)'}, 1: {title: 'Mean intensity (kg/ha/yr)'}},
        hAxis: {format: '####'},
        chartArea: {left: 60, right: 60, top: 40, bottom: 40}
      })
  );

  benchmarkBody.add(
    ui.Chart.feature.byFeature(nationalFc, 'year', ['green_pct', 'yellow_pct', 'red_pct'])
      .setChartType('AreaChart')
      .setOptions({
        title: 'National land-share benchmark mix',
        isStacked: true,
        colors: ['#2a9d8f', '#e9c46a', '#d62828'],
        vAxis: {title: 'Share of area (%)', viewWindow: {min: 0, max: 100}},
        hAxis: {format: '####'},
        chartArea: {left: 60, right: 18, top: 40, bottom: 40}
      })
  );

  // ── Regional bar chart (only when rows exist with valid region_name) ───────
  var yearRows     = regionalRowsForYear(year);
  var selectedRows = (selectedRegionName && selectedRegionName !== 'All Regions')
    ? yearRows.filter(function(r) { return r.region_name === selectedRegionName; })
    : yearRows.filter(function(r) { return !!r.region_name; })
              .sort(function(a, b) {
                return Number(b.mean_emission_per_ha) - Number(a.mean_emission_per_ha);
              }).slice(0, 8);

  if (selectedRows.length > 0) {
    var benchmarkFc = fcFromClientRows(selectedRows,
      ['year', 'region_id', 'mean_emission_per_ha', 'total_emission_kt']);
    benchmarkBody.add(
      ui.Chart.feature.byFeature(benchmarkFc, 'region_name', ['mean_emission_per_ha'])
        .setChartType('BarChart')
        .setOptions({
          title: (selectedRegionName && selectedRegionName !== 'All Regions')
            ? 'Selected region benchmark'
            : 'Highest-intensity regions in ' + year,
          colors: ['#b23a48'], legend: {position: 'none'},
          hAxis: {title: 'Mean emission per ha'},
          chartArea: {left: 140, right: 18, top: 40, bottom: 40}
        })
    );
  }

  // ── Driver charts ──────────────────────────────────────────────────────────
  if (selectedRegionName && selectedRegionName !== 'All Regions') {
    var driver = regionDriverRow(selectedRegionName);
    if (driver) {
      var driverFc = fcFromClientRows([driver], [
        'climate_pct', 'management_pct', 'temp_importance',
        'ndvi_importance', 'sm_importance', 'precip_importance', 'livestock_importance'
      ]);
      benchmarkBody.add(ui.Label(
        'Driver mix for ' + selectedRegionName + ': ' + driver.driver_category,
        labelStyle('12px', 'bold')
      ));
      benchmarkBody.add(
        ui.Chart.feature.byFeature(driverFc, 'region_name',
          ['ndvi_importance', 'sm_importance', 'temp_importance',
           'precip_importance', 'livestock_importance'])
          .setChartType('ColumnChart')
          .setOptions({
            title: 'Regional driver attribution',
            colors: ['#2a9d8f', '#3a86ff', '#f4a261', '#7b9e87', '#6d597a'],
            chartArea: {left: 60, right: 16, top: 40, bottom: 50},
            legend: {position: 'top'}
          })
      );
    }
  } else if (DRIVER_REGIONAL_SUMMARY && DRIVER_REGIONAL_SUMMARY.length > 0) {
    var driverFcAll = fcFromClientRows(
      DRIVER_REGIONAL_SUMMARY.filter(function(r) { return !!r.region_name; }),
      ['climate_pct', 'management_pct', 'climate_to_management_ratio']
    );
    benchmarkBody.add(
      ui.Chart.feature.byFeature(driverFcAll, 'region_name', ['climate_pct', 'management_pct'])
        .setChartType('ColumnChart')
        .setOptions({
          title: 'Climate vs management attribution by region',
          isStacked: true, colors: ['#457b9d', '#2a9d8f'],
          chartArea: {left: 60, right: 18, top: 40, bottom: 90},
          hAxis: {slantedText: true, slantedTextAngle: 45},
          vAxis: {title: 'Contribution (%)'}
        })
    );
  }

  // ── Hotspot queue ──────────────────────────────────────────────────────────
  hotspotBody.add(ui.Label('Priority Hotspots', labelStyle('13px', 'bold')));
  hotspotBody.add(ui.Label(
    'Ranked by priority score = area × mean emission × spatial density index (Gi*).',
    labelStyle('10px', 'normal', '#64748b')
  ));

  if (!HOTSPOT_PRIORITIES || HOTSPOT_PRIORITIES.length === 0) {
    hotspotBody.add(ui.Label('No hotspot data available.', labelStyle('11px')));
  } else {
    HOTSPOT_PRIORITIES
      .slice()
      .sort(function(a, b) { return Number(a.priority_rank) - Number(b.priority_rank); })
      .forEach(function(item) {
        var sevColor = item.severity === 'Extreme' ? '#7b0000' :
                       item.severity === 'High'    ? '#d62828' :
                       item.severity === 'Medium'  ? '#f4a261' : '#2a9d8f';

        hotspotBody.add(ui.Panel([
          ui.Label('#' + Number(item.priority_rank).toFixed(0), {
            fontSize: '13px', fontWeight: 'bold', color: '#0f172a',
            backgroundColor: '#e2e8f0', padding: '2px 7px', margin: '0 6px 0 0'
          }),
          ui.Label(item.severity || 'Unknown', {
            fontSize: '10px', fontWeight: 'bold', color: '#ffffff',
            backgroundColor: sevColor, padding: '2px 6px', margin: '0 6px 0 0'
          }),
          ui.Label((item.dominant_region || '').replace(/_/g, ' '),
            labelStyle('11px', 'bold', '#1f4e79'))
        ], ui.Panel.Layout.flow('horizontal'), {margin: '4px 0 2px 0'}));

        hotspotBody.add(ui.Label(
          '  Area: ' + Number(item.area_Mha || 0).toFixed(3) + ' Mha' +
          '   Mean: ' + Number(item.mean_emission || 0).toFixed(1) + ' kg/ha/yr' +
          '   Max: '  + Number(item.max_emission  || item.mean_emission || 0).toFixed(1),
          labelStyle('10px', 'normal', '#374151')
        ));
        hotspotBody.add(ui.Label(
          '  Priority score: ' + Number(item.priority_score || 0).toFixed(1) +
          '   Emission variability: ' + Number(item.emission_variability_pct || 0).toFixed(1) + '%' +
          '   Gi* severity: ' + Number(item.mean_gi_star || 0).toFixed(2),
          labelStyle('10px', 'normal', '#64748b')
        ));
      });

    hotspotBody.add(ui.Label(
      'Severity = spatial Gi* z-score magnitude.  Extreme > High > Medium.  ' +
      'Emission variability = (max − mean) / mean × 100.',
      labelStyle('10px', 'normal', '#94a3b8')
    ));
  }
}

// ── Point-level time-series for farm charts ────────────────────────────────
// FIX: use client-side Array.map (not ee.List.map) so year stays a plain JS
// number when passed to imageFromPattern.  ee.List.map converts elements to
// server-side ee.Number objects, making String(year) = "[object Object]" and
// breaking every asset path.  precip was also absent from the old stack.
function buildPointSeries(point) {
  var featureList = CONFIG.comparisonYears.map(function(year) {
    var ndvi   = imageFromPattern(CONFIG.imagePatterns.ndvi,   year, 'ndvi');
    var temp   = imageFromPattern(CONFIG.imagePatterns.temp,   year, 'temp');
    var precip = imageFromPattern(CONFIG.imagePatterns.precip, year, 'precip');
    var sm     = imageFromPattern(CONFIG.imagePatterns.sm,     year, 'sm');
    var bands  = ndvi.addBands([temp, precip, sm]);
    if (year >= 2019) {
      bands = bands.addBands(imageFromPattern(CONFIG.imagePatterns.ghg, year, 'ghg'));
    }
    var sample = bands.reduceRegion({
      reducer: ee.Reducer.first(),
      geometry: point,
      scale: CONFIG.analysisScale,
      maxPixels: 1e13
    }).set('year', year);
    return ee.Feature(point, sample);
  });
  return ee.FeatureCollection(featureList).sort('year');
}

function updateFarmCharts(feature, farmDetails) {
  chartsBody.clear();
  farmInfo.clear();
  farmDetails = farmDetails || {};

  var series    = buildPointSeries(feature.geometry());
  var envSeries = series.filter(ee.Filter.notNull(['year', 'ndvi', 'temp', 'precip', 'sm']));

  // ── Major results as text ──────────────────────────────────────────────────
  farmInfo.add(ui.Label(farmDetails.name || 'Selected Farm', labelStyle('14px', 'bold')));
  farmInfo.add(ui.Label(
    (farmDetails.province || 'Province') + ' | ' + (farmDetails.type || 'Facility'),
    labelStyle('11px', 'normal', '#5f6f7f')
  ));
  if (farmDetails.emissionClass) {
    var eColor = farmDetails.emissionClass === 'High'        ? '#d62828' :
                 farmDetails.emissionClass === 'Medium-High' ? '#f77f00' :
                 farmDetails.emissionClass === 'Medium-Low'  ? '#fcbf49' : '#2a9d8f';
    farmInfo.add(ui.Label('Emission Class: ' + farmDetails.emissionClass,
      labelStyle('12px', 'bold', eColor)));
  }
  if (farmDetails.meanEmission) {
    farmInfo.add(ui.Label(
      'Mean Emission: ' + Number(farmDetails.meanEmission).toFixed(1) + ' kg/ha/yr',
      labelStyle('11px')
    ));
  }
  if (farmDetails.trajectory) {
    var icon = farmDetails.trajectory === 'Declining' ? '↘ ' :
               farmDetails.trajectory === 'Rising'    ? '↗ ' : '→ ';
    var tCol = farmDetails.trajectory === 'Declining' ? '#2a9d8f' :
               farmDetails.trajectory === 'Rising'    ? '#d62828' : '#5f6f7f';
    farmInfo.add(ui.Label(icon + 'Emission Trend: ' + farmDetails.trajectory,
      labelStyle('11px', 'bold', tCol)));
  }
  if (farmDetails.priority) {
    var pCol = farmDetails.priority === 'High'   ? '#d62828' :
               farmDetails.priority === 'Medium' ? '#c99700' : '#2a9d8f';
    farmInfo.add(ui.Label('Intervention Priority: ' + farmDetails.priority,
      labelStyle('11px', 'normal', pCol)));
  }
  if (farmDetails.dominantDriver) {
    farmInfo.add(ui.Label('Dominant Driver: ' + farmDetails.dominantDriver,
      labelStyle('11px', 'normal', '#2a5880')));
  }
  updateDecisionRecommendation(farmDetails, regionSelect ? regionSelect.getValue() : 'All Regions');

  // ── Individual environmental trend charts ──────────────────────────────────
  function envChartOpts(title, color, yTitle) {
    return {
      title: title, colors: [color], lineWidth: 2, pointSize: 4,
      legend: {position: 'none'},
      vAxis: {title: yTitle},
      hAxis: {title: 'Year', format: '####'},
      chartArea: {left: 60, right: 16, top: 35, bottom: 40}
    };
  }

  chartsBody.add(
    ui.Chart.feature.byFeature(envSeries, 'year', ['ndvi'])
      .setChartType('LineChart')
      .setOptions(envChartOpts('NDVI — Vegetation Index', '#2a9d8f', 'NDVI (0–1)'))
  );
  chartsBody.add(
    ui.Chart.feature.byFeature(envSeries, 'year', ['temp'])
      .setChartType('LineChart')
      .setOptions(envChartOpts('Surface Temperature', '#f4a261', 'Temperature (°C)'))
  );
  chartsBody.add(
    ui.Chart.feature.byFeature(envSeries, 'year', ['precip'])
      .setChartType('LineChart')
      .setOptions(envChartOpts('Precipitation', '#577590', 'Precipitation (mm)'))
  );
  chartsBody.add(
    ui.Chart.feature.byFeature(envSeries, 'year', ['sm'])
      .setChartType('LineChart')
      .setOptions(envChartOpts('Soil Moisture', '#3a86ff', 'Soil Moisture (m³/m³)'))
  );
}

function updateDecisionRecommendation(farmDetails, selectedRegionName) {
  if (!decisionBody) return;
  decisionBody.clear();

  var year = leftYearSelect ? Number(leftYearSelect.getValue()) : CONFIG.years[CONFIG.years.length - 1];
  var regionRow = null;
  if (selectedRegionName && selectedRegionName !== 'All Regions') {
    var regionRows = TIER3_REGIONAL_SUMMARY.filter(function(r) {
      return Number(r.year) === Number(year) && r.region_name === selectedRegionName;
    });
    regionRow = regionRows.length ? regionRows[0] : null;
  }
  var driver = selectedRegionName && selectedRegionName !== 'All Regions'
    ? regionDriverRow(selectedRegionName) : null;

  var status = 'Watch';
  var color = '#c99700';
  var message = 'Monitor current conditions and compare benchmark movement before prioritizing intervention.';
  var nextStep = 'Review regional benchmark trend, driver mix, and farm-level outliers.';

  if (farmDetails && farmDetails.name) {
    var cls = farmDetails.emissionClass || 'Unknown';
    var priority = farmDetails.priority || 'Unknown';
    var trajectory = farmDetails.trajectory || 'Unknown';
    var dom = farmDetails.dominantDriver || (driver ? driver.driver_category : 'local drivers');

    if (priority === 'High' || cls === 'High' || trajectory === 'Rising') {
      status = 'Priority Action';
      color = '#d62828';
      message = 'Emissions or trend indicators point to elevated mitigation priority.';
      nextStep = 'Review manure timing, drainage risk, feed/livestock intensity, and local mitigation planning.';
    } else if (priority === 'Low' && trajectory === 'Declining') {
      status = 'Good';
      color = '#2a9d8f';
      message = 'Current facility indicators are comparatively strong.';
      nextStep = 'Maintain monitoring and document practices supporting the declining trajectory.';
    }
    decisionBody.add(ui.Label(status + ': ' + (farmDetails.name || 'Selected farm'), labelStyle('13px', 'bold', color)));
    decisionBody.add(ui.Label(message, labelStyle('11px', 'normal', '#334155')));
    decisionBody.add(ui.Label('Driver context: ' + dom + '. Next step: ' + nextStep,
      labelStyle('11px', 'normal', '#475569')));
    return;
  }

  if (regionRow) {
    var score = Number(regionRow.score || 0);
    if (score >= 66) {
      status = 'Good'; color = '#2a9d8f';
      message = 'Regional benchmark score is in the Good band.';
      nextStep = 'Protect high-performing areas and monitor farms with rising trajectories.';
    } else if (score < 33) {
      status = 'Priority Action'; color = '#d62828';
      message = 'Regional benchmark score is below the priority threshold.';
      nextStep = 'Prioritize high-emission farms and validate climate-management drivers before intervention planning.';
    }
    decisionBody.add(ui.Label(status + ': ' + selectedRegionName, labelStyle('13px', 'bold', color)));
    decisionBody.add(ui.Label('Benchmark score: ' + score.toFixed(1) + ' / 100.', labelStyle('11px', 'normal', '#334155')));
    if (driver) {
      decisionBody.add(ui.Label('Dominant driver group: ' + (driver.driver_category || 'Mixed') + '.', labelStyle('11px', 'normal', '#475569')));
    }
    decisionBody.add(ui.Label(nextStep, labelStyle('11px', 'normal', '#475569')));
    return;
  }

  decisionBody.add(ui.Label('Decision Recommendation', labelStyle('13px', 'bold', color)));
  decisionBody.add(ui.Label(message, labelStyle('11px', 'normal', '#334155')));
  decisionBody.add(ui.Label(nextStep, labelStyle('11px', 'normal', '#475569')));
}

function searchFarm() {
  if (!farmInfo || !chartsBody || !farmSearchBox) return;
  var query = String(farmSearchBox.getValue() || '').trim();
  farmInfo.clear();
  chartsBody.clear();
  if (!query) {
    farmInfo.add(ui.Label('Enter a facility name or province to search.', labelStyle('12px')));
    return;
  }
  farmInfo.add(ui.Label('Searching farms for "' + query + '"...', labelStyle('12px')));

  var matches = getFilteredFarms().filter(ee.Filter.or(
    ee.Filter.stringContains(CONFIG.farmFields.name, query),
    ee.Filter.stringContains(CONFIG.farmFields.province, query)
  ));

  matches.size().evaluate(function(count) {
    farmInfo.clear();
    chartsBody.clear();
    if (!count || count === 0) {
      farmInfo.add(ui.Label('No matching farm found with current filters.', labelStyle('12px')));
      return;
    }

    var selected = ee.Feature(matches.first());
    var geom = selected.geometry();
    if (leftMap) leftMap.centerObject(geom, 11);
    if (rightMap) rightMap.centerObject(geom, 11);
    if (inspectorMarker) {
      inspectorMarker.setEeObject(ee.FeatureCollection([selected]).style({
        color: '#0f172a', pointSize: 7, fillColor: '#ffffff'
      }));
    }
    if (rightInspectorMarker) {
      rightInspectorMarker.setEeObject(ee.FeatureCollection([selected]).style({
        color: '#0f172a', pointSize: 7, fillColor: '#ffffff'
      }));
    }

    ee.List([
      selected.get(CONFIG.farmFields.name),
      selected.get(CONFIG.farmFields.type),
      selected.get(CONFIG.farmFields.province),
      selected.get(CONFIG.farmFields.priority),
      selected.get(CONFIG.farmFields.emissionClass),
      selected.get(CONFIG.farmFields.trajectory),
      selected.get(CONFIG.farmFields.dominantDriver),
      selected.get(CONFIG.farmFields.meanEmission)
    ]).evaluate(function(vals) {
      updateFarmCharts(selected, {
        name:          vals[0] || 'Unknown Farm',
        type:          vals[1] || 'N/A',
        province:      vals[2] || 'N/A',
        priority:      vals[3] || null,
        emissionClass: vals[4] || null,
        trajectory:    vals[5] || null,
        dominantDriver:vals[6] || null,
        meanEmission:  vals[7] || null
      });
    }, function(err) {
      farmInfo.clear();
      farmInfo.add(ui.Label('Error loading farm details: ' + err,
        labelStyle('12px', 'normal', '#d62828')));
    });
  }, function(err) {
    farmInfo.clear();
    farmInfo.add(ui.Label('Farm search failed: ' + err,
      labelStyle('12px', 'normal', '#d62828')));
  });
}

function updateCrosshairInspector(coords, year) {
  if (!crosshairBody) return;
  crosshairBody.clear();
  crosshairBody.add(ui.Label(
    'Sampling at ' + coords.lon.toFixed(4) + ', ' + coords.lat.toFixed(4),
    labelStyle('12px', 'bold')
  ));

  year = Number(year || leftYearSelect.getValue());
  var point = ee.Geometry.Point([coords.lon, coords.lat]);
  var stack = getAnnualStack(year);

  stack.stack.reduceRegion({
    reducer: ee.Reducer.first(), geometry: point,
    scale: CONFIG.analysisScale, maxPixels: 1e13
  }).evaluate(function(v) {
    if (!v) {
      crosshairBody.add(ui.Label('No raster values at this location.', labelStyle('12px')));
      return;
    }
    crosshairBody.add(ui.Label('GHG: '                + Number(v.ghg    || 0).toFixed(2),  labelStyle('12px')));
    crosshairBody.add(ui.Label('NDVI: '               + Number(v.ndvi   || 0).toFixed(3),  labelStyle('12px')));
    crosshairBody.add(ui.Label('Precipitation: '      + Number(v.precip || 0).toFixed(2),  labelStyle('12px')));
    crosshairBody.add(ui.Label('Soil Moisture: '      + Number(v.sm     || 0).toFixed(3),  labelStyle('12px')));
    crosshairBody.add(ui.Label('Surface Temperature: '+ Number(v.temp   || 0).toFixed(2), labelStyle('12px')));
  });
}

function syncMapLayers(mapWidget, primaryLayerChoice, year) {
  year = Number(year);
  var stack = getAnnualStack(year);
  mapWidget.layers().reset([]);
  mapWidget.layers().add(layerFromChoice(primaryLayerChoice, stack));
  if (mapWidget === leftMap) mapWidget.layers().add(inspectorMarker);
  if (mapWidget === rightMap) mapWidget.layers().add(rightInspectorMarker);

  if (toggleRegions.getValue()) {
    mapWidget.layers().add(ui.Map.Layer(
      regions.style({color: '#1d3557', fillColor: '00000000', width: 2}),
      {}, 'Regions', true, 1
    ));
  }
  if (toggleFarms.getValue())    addFarmLayers(mapWidget);
  if (toggleCrops.getValue()) {
    mapWidget.layers().add(ui.Map.Layer(
      aafcMask.selfMask(), CONFIG.vis.crops, 'AAFC Crop Context', true, 0.35));
  }
  if (toggleHotspots.getValue()) {
    mapWidget.layers().add(ui.Map.Layer(
      maskForMapDisplay(hotspots), CONFIG.vis.hotspots, 'Hotspot Priority', true, 0.55));
  }
}

// Guard prevents crashes when UI callbacks fire before initializeDashboard
// has finished building the panel tree.
function updateMapsAndPanels() {
  if (!leftMap || !rightMap || !benchmarkSummaryBody) return;
  if (appStatusLabel) {
    appStatusLabel.setValue('● LIVE  |  Scenario: ' + leftYearSelect.getValue() + ' vs ' + rightYearSelect.getValue());
    appStatusLabel.style().set({color: '#10B981', backgroundColor: '#ECFDF5'});
  }
  syncMapLayers(leftMap,  leftLayerSelect.getValue(),  Number(leftYearSelect.getValue()));
  syncMapLayers(rightMap, rightLayerSelect.getValue(), Number(rightYearSelect.getValue()));
  renderFloatingLegend();
  renderInsights(Number(leftYearSelect.getValue()), regionSelect.getValue());
  renderBenchmarkSummary(Number(leftYearSelect.getValue()));
  renderBenchmarkPanels(Number(leftYearSelect.getValue()), regionSelect.getValue());
  updateSummaryKpis(Number(leftYearSelect.getValue()));
  updateDecisionRecommendation(null, regionSelect.getValue());
}

// ── UI Controls (module-level so onChange closures see the variables) ──────
var appTitle = ui.Label(
  'Spatial-AI GHG Decision Support Dashboard',
  {fontSize: '22px', fontWeight: 'bold', color: '#102a43', margin: '0 0 6px 0'}
);
var appSubtitle = ui.Label(
  'Interactive benchmarking across Canadian livestock agricultural regions with emission, ' +
  'farm-level trend analytics, and regional environmental correlation insights.',
  labelStyle('12px', 'normal', '#486581')
);

appStatusLabel = ui.Label('● Loading', {
  fontSize: '10px', fontWeight: 'bold', color: '#64748B',
  backgroundColor: '#F1F5F9', padding: '4px 7px', margin: '0 0 8px 0'
});

var leftYearSelect = ui.Select({
  items: CONFIG.years.map(String),
  value: String(CONFIG.years[CONFIG.years.length - 1]),
  onChange: updateMapsAndPanels,
  style: {stretch: 'horizontal'}
});

var rightYearSelect = ui.Select({
  items: CONFIG.years.map(String),
  value: String(CONFIG.years[0]),
  onChange: updateMapsAndPanels,
  style: {stretch: 'horizontal'}
});

var regionSelect = ui.Select({
  items: ['All Regions'].concat(REGION_SPECS.map(function(s) { return s.name; })),
  value: 'All Regions',
  onChange: function(name) {
    // Guard: leftMap / rightMap are undefined until initializeDashboard runs.
    if (!leftMap || !rightMap) return;
    if (name === 'All Regions') {
      leftMap.centerObject(CONFIG.canadaView, 4);
      rightMap.centerObject(CONFIG.canadaView, 4);
    } else {
      var spec = REGION_SPECS.filter(function(s) { return s.name === name; })[0];
      if (spec) {
        var bbox = ee.Geometry.Rectangle(spec.bounds);
        leftMap.centerObject(bbox, 7);
        rightMap.centerObject(bbox, 7);
      }
    }
    renderInsights(Number(leftYearSelect.getValue()), name);
    renderBenchmarkPanels(Number(leftYearSelect.getValue()), name);
    updateDecisionRecommendation(null, name);
  },
  style: {stretch: 'horizontal'}
});

var leftLayerSelect = ui.Select({
  items: ['GHG Emissions', 'NDVI', 'Surface Temperature', 'Precipitation', 'Soil Moisture',
          'NDVI Condition', 'Temperature Condition', 'Precipitation Condition', 'Soil Moisture Condition',
          'Regional Benchmark Status', 'Regional Benchmark Score',
          'Benchmark Performance', 'Benchmark Score (2025)', 'Bivariate GHG x SM'],
  value: 'GHG Emissions',
  onChange: updateMapsAndPanels
});

var rightLayerSelect = ui.Select({
  items: ['Soil Moisture', 'Precipitation', 'Regional Benchmark Status', 'Regional Benchmark Score',
          'Benchmark Performance', 'GHG Emissions', 'NDVI', 'Surface Temperature',
          'NDVI Condition', 'Temperature Condition', 'Precipitation Condition', 'Soil Moisture Condition',
          'Benchmark Score (2025)', 'Bivariate GHG x SM'],
  value: 'Soil Moisture',
  onChange: updateMapsAndPanels
});

var toggleRegions  = ui.Checkbox({label: 'Regions',           value: true,  onChange: updateMapsAndPanels});
var toggleFarms    = ui.Checkbox({label: 'Farm facilities',    value: false, onChange: updateMapsAndPanels});
var toggleCrops    = ui.Checkbox({label: 'AAFC crop context',  value: false, onChange: updateMapsAndPanels});
var toggleHotspots = ui.Checkbox({label: 'Hotspot priorities', value: false, onChange: updateMapsAndPanels});

var farmEmissionSelect = ui.Select({
  items: ['All', 'Low', 'Medium-Low', 'Medium-High', 'High'], value: 'All',
  onChange: updateMapsAndPanels, style: {stretch: 'horizontal'}
});
var farmPrioritySelect = ui.Select({
  items: ['All', 'Low', 'Medium', 'High'], value: 'All',
  onChange: updateMapsAndPanels, style: {stretch: 'horizontal'}
});
var farmTrajectorySelect = ui.Select({
  items: ['All', 'Declining', 'Stable', 'Rising'], value: 'All',
  onChange: updateMapsAndPanels, style: {stretch: 'horizontal'}
});
var farmSearchBox = ui.Textbox({placeholder: 'Facility name or province', style: {stretch: 'horizontal'}});
var farmSearchButton = ui.Button({label: 'Search farm', onClick: searchFarm});

// ── Global panel references (assigned inside initializeDashboard) ──────────
var leftMap, rightMap, inspectorMarker, rightInspectorMarker;
var kpiPanel, summaryCard;
var benchmarkSummaryBody, benchmarkSummaryCard, benchmarkSummaryTitle;
var insightsBody, insightsCard;
var benchmarkBody, benchmarkCard;
var hotspotBody,  hotspotCard;
var farmInfo, chartsBody, farmCard;
var decisionBody, decisionCard;
var crosshairBody;
var kpiFootnoteBody;
var legendBody, legendToggle;
var legendExpanded = true;

// ── Dashboard initializer ──────────────────────────────────────────────────
// Called by loadSummaryData once all five asset evaluate() calls complete.
function initializeDashboard() {
  leftMap  = ui.Map();
  rightMap = ui.Map();
  leftMap.setOptions('SATELLITE');
  rightMap.setOptions('SATELLITE');
  leftMap.style().set('cursor', 'crosshair');
  rightMap.style().set('cursor', 'crosshair');
  ui.Map.Linker([leftMap, rightMap]);
  leftMap.setControlVisibility({all: true, mapTypeControl: false});
  rightMap.setControlVisibility({all: true, mapTypeControl: false});

  legendBody = ui.Panel();
  legendToggle = ui.Button({
    label: 'Hide legend',
    onClick: function() {
      legendExpanded = !legendExpanded;
      renderFloatingLegend();
    },
    style: {stretch: 'horizontal', margin: '0 0 5px 0'}
  });
  var floatingLegend = ui.Panel({
    widgets: [
      ui.Label('Active Legends', {
        fontSize: '11px', fontWeight: 'bold', color: '#0F172A', margin: '0 0 2px 0'
      }),
      legendToggle,
      legendBody
    ],
    style: {
      position: 'bottom-right', width: '260px', padding: '7px',
      backgroundColor: 'rgba(255,255,255,0.92)', border: '1px solid #CBD5E1'
    }
  });

  inspectorMarker = ui.Map.Layer(ee.FeatureCollection([]), {}, 'Inspector');
  rightInspectorMarker = ui.Map.Layer(ee.FeatureCollection([]), {}, 'Inspector');
  leftMap.layers().add(inspectorMarker);
  rightMap.layers().add(rightInspectorMarker);

  function handleMapClick(coords, activeYear) {
    updateCrosshairInspector(coords, activeYear);
    var point = ee.Geometry.Point([coords.lon, coords.lat]);
    inspectorMarker.setEeObject(
      ee.FeatureCollection([ee.Feature(point)])
        .style({color: '#0f172a', pointSize: 6, fillColor: '#ffffff'})
    );
    rightInspectorMarker.setEeObject(
      ee.FeatureCollection([ee.Feature(point)])
        .style({color: '#0f172a', pointSize: 6, fillColor: '#ffffff'})
    );

    if (!farmInfo || !chartsBody) return;
    farmInfo.clear();
    chartsBody.clear();
    farmInfo.add(ui.Label('Searching for nearby farms...', labelStyle('12px')));

    var farmCollection = getFilteredFarms()
      .map(function(f) { return f.set('distance_m', f.geometry().distance(point)); })
      .filter(ee.Filter.lte('distance_m', CONFIG.farmSearchRadiusMeters))
      .sort('distance_m');

    farmCollection.size().evaluate(function(count) {
      if (!farmInfo || !chartsBody) return;
      farmInfo.clear();
      chartsBody.clear();

      if (!count || count === 0) {
        farmInfo.add(ui.Label('No farm found within 5 km of this location.', labelStyle('12px')));
        return;
      }

      var selected = ee.Feature(farmCollection.first());
      ee.List([
        selected.get(CONFIG.farmFields.name),
        selected.get(CONFIG.farmFields.type),
        selected.get(CONFIG.farmFields.province),
        selected.get(CONFIG.farmFields.priority),
        selected.get(CONFIG.farmFields.emissionClass),
        selected.get(CONFIG.farmFields.trajectory),
        selected.get(CONFIG.farmFields.dominantDriver),
        selected.get(CONFIG.farmFields.meanEmission)
      ]).evaluate(function(vals) {
        if (!farmInfo || !chartsBody) return;
        updateFarmCharts(selected, {
          name:          vals[0] || 'Unknown Farm',
          type:          vals[1] || 'N/A',
          province:      vals[2] || 'N/A',
          priority:      vals[3] || null,
          emissionClass: vals[4] || null,
          trajectory:    vals[5] || null,
          dominantDriver:vals[6] || null,
          meanEmission:  vals[7] || null
        });
      }, function(err) {
        if (farmInfo) {
          farmInfo.clear();
          farmInfo.add(ui.Label('Error loading farm details: ' + err,
            labelStyle('12px', 'normal', '#d62828')));
        }
      });
    });
  }

  leftMap.onClick(function(coords) {
    handleMapClick(coords, Number(leftYearSelect.getValue()));
  });
  rightMap.onClick(function(coords) {
    handleMapClick(coords, Number(rightYearSelect.getValue()));
  });

  // ── Build side-panel widgets ─────────────────────────────────────────
  var controlsCard = panelCard();
  controlsCard.add(ui.Label('Scenario Controls', labelStyle('14px', 'bold')));
  controlsCard.add(ui.Label('Left map year',  labelStyle('11px', 'bold', '#5a6b7b')));
  controlsCard.add(leftYearSelect);
  controlsCard.add(ui.Label('Right map year', labelStyle('11px', 'bold', '#5a6b7b')));
  controlsCard.add(rightYearSelect);
  controlsCard.add(ui.Label('Region focus',  labelStyle('11px', 'bold', '#5a6b7b')));
  controlsCard.add(regionSelect);
  controlsCard.add(ui.Label('Left map',      labelStyle('11px', 'bold', '#5a6b7b')));
  controlsCard.add(leftLayerSelect);
  controlsCard.add(ui.Label('Right map',     labelStyle('11px', 'bold', '#5a6b7b')));
  controlsCard.add(rightLayerSelect);
  controlsCard.add(ui.Label('Layer toggles', labelStyle('11px', 'bold', '#5a6b7b')));
  controlsCard.add(ui.Panel(
    [toggleRegions, toggleFarms, toggleCrops, toggleHotspots],
    ui.Panel.Layout.flow('vertical')
  ));
  controlsCard.add(ui.Label('Farm filters', labelStyle('11px', 'bold', '#5a6b7b')));
  controlsCard.add(ui.Label('Emission class', labelStyle('10px', 'normal', '#64748b')));
  controlsCard.add(farmEmissionSelect);
  controlsCard.add(ui.Label('Priority', labelStyle('10px', 'normal', '#64748b')));
  controlsCard.add(farmPrioritySelect);
  controlsCard.add(ui.Label('Trajectory', labelStyle('10px', 'normal', '#64748b')));
  controlsCard.add(farmTrajectorySelect);
  controlsCard.add(ui.Label('Farm search', labelStyle('10px', 'normal', '#64748b')));
  controlsCard.add(ui.Panel([farmSearchBox, farmSearchButton], ui.Panel.Layout.flow('horizontal')));

  kpiPanel        = ui.Panel({layout: ui.Panel.Layout.flow('vertical'), style: {margin: '0 0 6px 0'}});
  kpiFootnoteBody = ui.Panel();
  summaryCard = panelCard();
  summaryCard.add(ui.Label('Decision Snapshot', labelStyle('14px', 'bold')));
  summaryCard.add(kpiPanel);
  summaryCard.add(kpiFootnoteBody);

  benchmarkSummaryBody  = ui.Panel();
  benchmarkSummaryCard  = panelCard();
  benchmarkSummaryTitle = ui.Label('Benchmark Summary', labelStyle('14px', 'bold'));
  benchmarkSummaryCard.add(benchmarkSummaryTitle);
  benchmarkSummaryCard.add(benchmarkSummaryBody);

  insightsBody = ui.Panel();
  insightsCard = panelCard();
  insightsCard.add(ui.Label('Insights', labelStyle('14px', 'bold')));
  insightsCard.add(insightsBody);

  decisionBody = ui.Panel();
  decisionCard = panelCard();
  decisionCard.add(ui.Label('Decision Recommendation', labelStyle('14px', 'bold')));
  decisionCard.add(decisionBody);

  benchmarkBody = ui.Panel();
  benchmarkCard = panelCard();
  benchmarkCard.add(ui.Label('Benchmarks', labelStyle('14px', 'bold')));
  benchmarkCard.add(benchmarkBody);

  hotspotBody = ui.Panel();
  hotspotCard = panelCard();
  hotspotCard.add(ui.Label('Hotspot Queue', labelStyle('14px', 'bold')));
  hotspotCard.add(hotspotBody);

  farmInfo   = ui.Panel();
  chartsBody = ui.Panel();
  farmCard   = panelCard();
  farmCard.add(ui.Label('Facility Analytics', labelStyle('14px', 'bold')));
  farmCard.add(ui.Label(
    'Click a farm or any map location to inspect annual GHG, NDVI, temperature, ' +
    'precipitation, and soil moisture trends.',
    labelStyle('11px', 'normal', '#5f6f7f')
  ));
  farmCard.add(farmInfo);
  farmCard.add(chartsBody);

  crosshairBody = ui.Panel();
  var crosshairCard = panelCard();
  crosshairCard.add(ui.Label('Crosshair Inspector', labelStyle('14px', 'bold')));
  crosshairCard.add(ui.Label(
    'Click either map to sample Emission, and environmental covariates at that point.',
    labelStyle('11px', 'normal', '#5f6f7f')
  ));
  crosshairCard.add(crosshairBody);

  if (false) {
  var legendCard = panelCard();
  legendCard.add(ui.Label('Legends', labelStyle('14px', 'bold')));
  legendCard.add(makeLegend('GHG Emissions  (kg CO₂e / ha / yr)',
    CONFIG.vis.ghg.palette,    CONFIG.vis.ghg.min,    CONFIG.vis.ghg.max));
  legendCard.add(makeLegend('NDVI',
    CONFIG.vis.ndvi.palette,   CONFIG.vis.ndvi.min,   CONFIG.vis.ndvi.max));
  legendCard.add(makeLegend('Surface Temperature  (°C)',
    CONFIG.vis.temp.palette,   CONFIG.vis.temp.min,   CONFIG.vis.temp.max));
  legendCard.add(makeLegend('Precipitation  (mm)',
    CONFIG.vis.precip.palette, CONFIG.vis.precip.min, CONFIG.vis.precip.max));
  legendCard.add(makeLegend('Soil Moisture  (m³ / m³)',
    CONFIG.vis.sm.palette,     CONFIG.vis.sm.min,     CONFIG.vis.sm.max));
  legendCard.add(makeCategoricalLegend('Benchmark Status', [
    {color: '#2a9d8f', label: 'Good',            note: 'Score ≥ 66 — low-emission area dominates'},
    {color: '#e9c46a', label: 'Watch',           note: 'Score 33–65 — monitor closely'},
    {color: '#d62828', label: 'Priority Action', note: 'Score < 33 — high-emission area dominates'}
  ]));
  legendCard.add(makeLegend('Benchmark Score  (0–100)',
    CONFIG.vis.benchmarkScore.palette,
    CONFIG.vis.benchmarkScore.min, CONFIG.vis.benchmarkScore.max));
  legendCard.add(makeCategoricalLegend('Farm Emission Class  (kg CO₂e / ha / yr)', [
    {color: '#2a9d8f', label: 'Low',         note: '≤ 236 kg/ha/yr — below green threshold'},
    {color: '#fcbf49', label: 'Medium-Low',  note: '236–303 kg/ha/yr — watch band'},
    {color: '#f77f00', label: 'Medium-High', note: '303–360 kg/ha/yr — above red threshold'},
    {color: '#d62828', label: 'High',        note: '> 360 kg/ha/yr — highest emission intensity'}
  ]));

  }

  var sidePanel = ui.Panel({
    widgets: [
      appTitle, appSubtitle, appStatusLabel,
      summaryCard, benchmarkSummaryCard, controlsCard,
      insightsCard, decisionCard, farmCard, crosshairCard,
      benchmarkCard, hotspotCard
    ],
    layout: ui.Panel.Layout.flow('vertical'),
    style: {width: '430px', padding: '10px', backgroundColor: '#f8fbff'}
  });

  var app = ui.Panel({
    layout: ui.Panel.Layout.flow('horizontal'),
    style: {stretch: 'both'}
  });
  var splitMapPanel = ui.SplitPanel({
    firstPanel: leftMap, secondPanel: rightMap,
    orientation: 'horizontal', wipe: true,
    style: {stretch: 'both'}
  });
  var mapShell = ui.Panel({
    widgets: [splitMapPanel, floatingLegend],
    layout: ui.Panel.Layout.absolute(),
    style: {stretch: 'both'}
  });
  app.add(sidePanel);
  app.add(mapShell);

  ui.root.clear();
  ui.root.add(app);

  leftMap.centerObject(CONFIG.canadaView, 4);
  rightMap.centerObject(CONFIG.canadaView, 4);
  updateMapsAndPanels();
}