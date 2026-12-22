// Render the bundled measurements without a network request, including on file URLs.
function drawResults({ benchmark, cifar10, miss }) {
  const fixed = (value, digits, unit = '') =>
    Number.isFinite(value) ? value.toFixed(digits) + unit : '—';
  const percent = value => Number.isFinite(value) ? fixed(value * 100, 0, '%') : '—';
  const colors = ['#526584', '#05897f', '#155bee', '#c4671c'];

  function controls(id, render) {
    const buttons = document.querySelectorAll('#' + id + ' button');
    for (const button of buttons) {
      button.addEventListener('click', () => {
        for (const other of buttons) other.setAttribute('aria-pressed', String(other === button));
        render(button.value);
      });
      if (button.getAttribute('aria-pressed') === 'true') render(button.value);
    }
  }

  function bar(value, maximum, label) {
    if (!Number.isFinite(value)) return '<td>—</td>';
    const width = maximum > 0 ? 100 * value / maximum : 0;
    return '<td><div class="bar-value">' + label +
      '<i aria-hidden="true" style="--size:' + width + '%"></i></div></td>';
  }

  controls('runtime', resolution => {
    const rows = benchmark.filter(row => row.resolution === Number(resolution));
    const max = key => Math.max(0, ...rows.map(row => row[key]).filter(Number.isFinite));
    document.querySelector('#runtime tbody').innerHTML = rows.map(row =>
      '<tr><th scope="row">' + percent(row.keep_rate) + '</th>' +
      bar(row.step_ms, max('step_ms'), fixed(row.step_ms, 2)) +
      bar(row.images_s, max('images_s'), fixed(row.images_s, 0)) +
      bar(row.peak_mib, max('peak_mib'), fixed(row.peak_mib, 1)) +
      '<td>' + fixed(row.speedup, 2, '×') + '</td></tr>'
    ).join('');
  });

  document.querySelector('#cifar tbody').innerHTML = cifar10.map((row, index) =>
    '<tr><th scope="row"><i class="key" style="background:' + colors[index] + '"></i>' +
    percent(row.keep_rate) + '</th><td>' + fixed(row.train_s, 2) + '</td><td>' +
    fixed(row.test_acc_pct, 2, '%') + '</td></tr>'
  ).join('');

  const curve = document.querySelector('#curve');
  function drawCurve(metric) {
    const accuracy = metric === 'val_acc_pct';
    const title = accuracy ? 'Validation accuracy (%)' : 'Mean training loss';
    const values = cifar10.flatMap(row => row.history.map(point => point[metric])).filter(Number.isFinite);
    const tick = accuracy ? 10 : 0.5;
    const low = Math.floor(Math.min(...values) / tick) * tick;
    const high = Math.ceil(Math.max(...values) / tick) * tick;
    const width = Math.max(220, curve.clientWidth);
    const x = epoch => 40 + (width - 54) * (epoch - 1) / 19;
    const y = value => 170 - 140 * (value - low) / (high - low);
    const legend = cifar10.map((row, i) => '<span><i class="key" style="background:' +
      colors[i] + '"></i>' + percent(row.keep_rate) + '</span>').join('');
    let svg = '<svg role="img" aria-label="' + title + ' by epoch and keep rate" viewBox="0 0 ' + width + ' 206">';
    svg += '<text x="0" y="13">' + title + '</text>';
    for (let v = low; v <= high; v += tick) {
      svg += '<path stroke="#d9e3f1" d="M40 ' + y(v) + 'H' + (width - 14) + '"/>' +
        '<text x="32" y="' + (y(v) + 4) + '" text-anchor="end">' + v + '</text>';
    }
    for (const epoch of [1, 5, 10, 15, 20]) {
      svg += '<text x="' + x(epoch) + '" y="187" text-anchor="middle">' + epoch + '</text>';
    }
    svg += '<text x="50%" y="204" text-anchor="middle">Epoch</text>';
    cifar10.forEach(({ history, keep_rate }, i) => {
      let path = '';
      let command = 'M';
      for (const point of history) {
        if (!Number.isFinite(point[metric])) {
          command = 'M';
          continue;
        }
        path += command + x(point.epoch) + ' ' + y(point[metric]);
        command = 'L';
      }
      svg += '<path d="' + path + '" fill="none" stroke="' + colors[i] +
        '" stroke-width="2.4" stroke-linejoin="round"><title>' + percent(keep_rate) + ' kept</title></path>';
    });
    curve.innerHTML = svg + '</svg><div class="legend">Keep ' + legend + '</div>';
  }
  controls('cifar', drawCurve);
  new ResizeObserver(() => drawCurve(document.querySelector('#cifar [aria-pressed="true"]').value))
    .observe(curve);

  controls('omission', retained => {
    document.querySelector('#coverage').textContent = 'Keep ' + retained + ' of 16 patches · Miss probability';
    document.querySelector('#omission tbody').innerHTML = miss
      .filter(row => row.M === Number(retained))
      .map(row => '<tr><th scope="row">' + row.K + '</th>' +
        bar(row.theory, 1, fixed(row.theory * 100, 2, '%')) +
        bar(row.observed, 1, fixed(row.observed * 100, 2, '%')) + '</tr>').join('');
  });
}

// Snapshot of the rows arrays in data/{benchmark,cifar10,miss}.json.
drawResults({
  benchmark: [
    {"resolution":224,"keep_rate":1.0,"batch":32,"step_ms":11.043900000000217,"images_s":2897.5271416799656,"peak_mib":272.6279296875,"speedup":1.0},
    {"resolution":224,"keep_rate":0.75,"batch":32,"step_ms":9.043850000000297,"images_s":3538.316093256627,"peak_mib":240.154296875,"speedup":1.221150284447426},
    {"resolution":224,"keep_rate":0.5,"batch":32,"step_ms":7.897200000000382,"images_s":4052.0690877777506,"peak_mib":183.35693359375,"speedup":1.3984576812034244},
    {"resolution":224,"keep_rate":0.25,"batch":32,"step_ms":8.062350000000329,"images_s":3969.0660911519217,"peak_mib":131.72412109375,"speedup":1.369811531377299},
    {"resolution":384,"keep_rate":1.0,"batch":32,"step_ms":36.3083000000004,"images_s":881.341180942089,"peak_mib":716.857421875,"speedup":1.0},
    {"resolution":384,"keep_rate":0.75,"batch":32,"step_ms":25.95140000000029,"images_s":1233.0741308753918,"peak_mib":581.958984375,"speedup":1.3990882958144837},
    {"resolution":384,"keep_rate":0.5,"batch":32,"step_ms":17.68035000000001,"images_s":1809.9189212883218,"peak_mib":435.232421875,"speedup":2.0535962240566716},
    {"resolution":384,"keep_rate":0.25,"batch":32,"step_ms":11.90844999999996,"images_s":2687.167515503706,"peak_mib":293.71484375,"speedup":3.048952634473884},
  ],
  cifar10: [
    {"keep_rate":1.0,"epochs":20,"train_s":19.216220600000003,"test_acc_pct":52.02,"history":[{"epoch":1,"train_loss":2.0182544921875,"val_acc_pct":29.65},{"epoch":2,"train_loss":1.8221498046875,"val_acc_pct":32.8},{"epoch":3,"train_loss":1.7015599609375,"val_acc_pct":37.15},{"epoch":4,"train_loss":1.6410412109375,"val_acc_pct":39.6},{"epoch":5,"train_loss":1.53066484375,"val_acc_pct":41.2},{"epoch":6,"train_loss":1.4416576171875,"val_acc_pct":44.1},{"epoch":7,"train_loss":1.379355859375,"val_acc_pct":40.75},{"epoch":8,"train_loss":1.34221630859375,"val_acc_pct":47.95},{"epoch":9,"train_loss":1.2189787109375,"val_acc_pct":48.75},{"epoch":10,"train_loss":1.14984716796875,"val_acc_pct":50.85},{"epoch":11,"train_loss":1.06310703125,"val_acc_pct":51.25},{"epoch":12,"train_loss":0.9591623046875,"val_acc_pct":52.0},{"epoch":13,"train_loss":0.88271142578125,"val_acc_pct":53.05},{"epoch":14,"train_loss":0.7771162109375,"val_acc_pct":52.75},{"epoch":15,"train_loss":0.67828896484375,"val_acc_pct":52.65},{"epoch":16,"train_loss":0.6003244140625,"val_acc_pct":52.55},{"epoch":17,"train_loss":0.53090693359375,"val_acc_pct":53.75},{"epoch":18,"train_loss":0.477293408203125,"val_acc_pct":53.45},{"epoch":19,"train_loss":0.446492822265625,"val_acc_pct":53.5},{"epoch":20,"train_loss":0.428023095703125,"val_acc_pct":53.25}]},
    {"keep_rate":0.75,"epochs":20,"train_s":12.994174099999999,"test_acc_pct":55.16,"history":[{"epoch":1,"train_loss":2.018871484375,"val_acc_pct":28.9},{"epoch":2,"train_loss":1.8489818359375,"val_acc_pct":32.25},{"epoch":3,"train_loss":1.7297666015625,"val_acc_pct":35.95},{"epoch":4,"train_loss":1.6643787109375,"val_acc_pct":39.1},{"epoch":5,"train_loss":1.5754619140625,"val_acc_pct":40.75},{"epoch":6,"train_loss":1.5053974609375,"val_acc_pct":44.65},{"epoch":7,"train_loss":1.4228994140625,"val_acc_pct":46.05},{"epoch":8,"train_loss":1.3742306640625,"val_acc_pct":47.75},{"epoch":9,"train_loss":1.2938146484375,"val_acc_pct":49.0},{"epoch":10,"train_loss":1.266388671875,"val_acc_pct":50.85},{"epoch":11,"train_loss":1.177656640625,"val_acc_pct":53.9},{"epoch":12,"train_loss":1.10323095703125,"val_acc_pct":51.5},{"epoch":13,"train_loss":1.06142216796875,"val_acc_pct":55.05},{"epoch":14,"train_loss":0.98685986328125,"val_acc_pct":55.2},{"epoch":15,"train_loss":0.937757421875,"val_acc_pct":56.85},{"epoch":16,"train_loss":0.87392802734375,"val_acc_pct":55.95},{"epoch":17,"train_loss":0.829628125,"val_acc_pct":56.95},{"epoch":18,"train_loss":0.789914453125,"val_acc_pct":56.45},{"epoch":19,"train_loss":0.77706533203125,"val_acc_pct":56.8},{"epoch":20,"train_loss":0.745719921875,"val_acc_pct":56.85}]},
    {"keep_rate":0.5,"epochs":20,"train_s":13.038763500000009,"test_acc_pct":56.69,"history":[{"epoch":1,"train_loss":2.0322294921875,"val_acc_pct":31.15},{"epoch":2,"train_loss":1.865575390625,"val_acc_pct":31.85},{"epoch":3,"train_loss":1.76376796875,"val_acc_pct":36.55},{"epoch":4,"train_loss":1.6962525390625,"val_acc_pct":39.2},{"epoch":5,"train_loss":1.6227408203125,"val_acc_pct":39.75},{"epoch":6,"train_loss":1.56803427734375,"val_acc_pct":44.35},{"epoch":7,"train_loss":1.501113671875,"val_acc_pct":42.45},{"epoch":8,"train_loss":1.4811677734375,"val_acc_pct":49.05},{"epoch":9,"train_loss":1.38531796875,"val_acc_pct":46.55},{"epoch":10,"train_loss":1.3731630859375,"val_acc_pct":49.55},{"epoch":11,"train_loss":1.29697451171875,"val_acc_pct":54.15},{"epoch":12,"train_loss":1.2435154296875,"val_acc_pct":52.2},{"epoch":13,"train_loss":1.2080306640625,"val_acc_pct":54.0},{"epoch":14,"train_loss":1.1485802734375,"val_acc_pct":55.3},{"epoch":15,"train_loss":1.1206474609375,"val_acc_pct":55.05},{"epoch":16,"train_loss":1.0721244140625,"val_acc_pct":56.55},{"epoch":17,"train_loss":1.0445921875,"val_acc_pct":56.9},{"epoch":18,"train_loss":1.0244375,"val_acc_pct":56.9},{"epoch":19,"train_loss":0.9995400390625,"val_acc_pct":56.95},{"epoch":20,"train_loss":0.99222568359375,"val_acc_pct":56.95}]},
    {"keep_rate":0.25,"epochs":20,"train_s":12.948681699999987,"test_acc_pct":53.63,"history":[{"epoch":1,"train_loss":2.0576017578125,"val_acc_pct":28.8},{"epoch":2,"train_loss":1.9123009765625,"val_acc_pct":31.1},{"epoch":3,"train_loss":1.846921484375,"val_acc_pct":34.95},{"epoch":4,"train_loss":1.7989296875,"val_acc_pct":39.8},{"epoch":5,"train_loss":1.744271484375,"val_acc_pct":35.15},{"epoch":6,"train_loss":1.6999005859375,"val_acc_pct":41.45},{"epoch":7,"train_loss":1.6447716796875,"val_acc_pct":38.15},{"epoch":8,"train_loss":1.6488734375,"val_acc_pct":43.0},{"epoch":9,"train_loss":1.58308193359375,"val_acc_pct":42.05},{"epoch":10,"train_loss":1.5498064453125,"val_acc_pct":47.2},{"epoch":11,"train_loss":1.51424501953125,"val_acc_pct":49.35},{"epoch":12,"train_loss":1.45408134765625,"val_acc_pct":49.05},{"epoch":13,"train_loss":1.4484705078125,"val_acc_pct":52.15},{"epoch":14,"train_loss":1.40115029296875,"val_acc_pct":51.25},{"epoch":15,"train_loss":1.3772107421875,"val_acc_pct":54.2},{"epoch":16,"train_loss":1.33761494140625,"val_acc_pct":53.9},{"epoch":17,"train_loss":1.323152734375,"val_acc_pct":55.3},{"epoch":18,"train_loss":1.31771923828125,"val_acc_pct":55.7},{"epoch":19,"train_loss":1.3125681640625,"val_acc_pct":55.85},{"epoch":20,"train_loss":1.2907947265625,"val_acc_pct":56.35}]},
  ],
  miss: [
    {"K":1,"M":4,"misses":7540,"theory":0.75,"observed":0.754},
    {"K":1,"M":8,"misses":4997,"theory":0.5,"observed":0.4997},
    {"K":1,"M":12,"misses":2509,"theory":0.25,"observed":0.2509},
    {"K":1,"M":16,"misses":0,"theory":0.0,"observed":0.0},
    {"K":2,"M":4,"misses":5451,"theory":0.55,"observed":0.5451},
    {"K":2,"M":8,"misses":2315,"theory":0.23333333333333334,"observed":0.2315},
    {"K":2,"M":12,"misses":531,"theory":0.05,"observed":0.0531},
    {"K":2,"M":16,"misses":0,"theory":0.0,"observed":0.0},
    {"K":3,"M":4,"misses":3881,"theory":0.39285714285714285,"observed":0.3881},
    {"K":3,"M":8,"misses":983,"theory":0.1,"observed":0.0983},
    {"K":3,"M":12,"misses":72,"theory":0.007142857142857143,"observed":0.0072},
    {"K":3,"M":16,"misses":0,"theory":0.0,"observed":0.0},
    {"K":4,"M":4,"misses":2802,"theory":0.27197802197802196,"observed":0.2802},
    {"K":4,"M":8,"misses":363,"theory":0.038461538461538464,"observed":0.0363},
    {"K":4,"M":12,"misses":5,"theory":0.0005494505494505495,"observed":0.0005},
    {"K":4,"M":16,"misses":0,"theory":0.0,"observed":0.0},
    {"K":8,"M":4,"misses":377,"theory":0.038461538461538464,"observed":0.0377},
    {"K":8,"M":8,"misses":1,"theory":7.77000777000777e-05,"observed":0.0001},
    {"K":8,"M":12,"misses":0,"theory":0.0,"observed":0.0},
    {"K":8,"M":16,"misses":0,"theory":0.0,"observed":0.0},
  ],
});
