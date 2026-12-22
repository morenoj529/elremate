/* El remate — Lógica editorial paginada estática (sin APIs externas) */

(function () {
  'use strict';

  var THEME_STORAGE_KEY = 'el-remate-tema';
  var LEGACY_THEME_KEY = 'patio-nueve-tema';
  var READ_STORAGE_KEY = 'el-remate-leidos';
  var LATEST_URL = './data/latest.json';
  var ARCHIVE_INDEX_URL = './data/archivo/index.json';
  var MAX_TRACKED_EDITIONS = 10;

  var FALLBACK_EDITION = {
    id: 'respaldo-dominical',
    numeroEdicion: 'Ed. 014',
    tipoEdicion: 'Dominical',
    fecha: 'Domingo, 20 de diciembre de 2026',
    apertura: {
      numeroEdicion: 'Ed. 014',
      titulo: 'Volver al ritmo de una página que se termina',
      bajada:
        'Edición ficticia de respaldo cargada localmente con portada editorial, pronóstico para Los Mochis, artículos breves, crónica deportiva y reportaje semanal.',
      autor: 'Kragor',
      imagen: null,
      parrafos: [
        'Durante años confundimos estar informados con mantener abiertas decenas de pestañas que se actualizan cada minuto. El resultado no fue mayor claridad, sino una sensación constante de urgencia que rara vez distingue entre un hecho relevante y una anécdota pasajera.',
        'Un periódico personal con principio y final obliga a ejercer un oficio antiguo: jerarquizar. No todo merece el mismo titular ni el mismo espacio en la mañana del domingo.'
      ],
      apunteEditorial: {
        etiqueta: 'Apunte editorial',
        texto:
          'Informar bien no consiste en llegar primero al ruido del día, sino en ofrecer contexto suficiente para entender qué cambió y qué sigue igual.',
        autor: 'Kragor'
      },
      relacionado: {
        etiqueta: 'En este número',
        texto: 'Explorar los artículos disponibles',
        seccion: '#noticias'
      }
    },
    enSeguimiento: [
      {
        nota: 'Serie semanal:',
        titulo: 'Memoria humana y reconstrucciones cotidianas',
        seccion: '#limites'
      }
    ],
    clima: {
      ciudad: 'Los Mochis, Sinaloa',
      autor: 'Plorba',
      resumen:
        'Cielo mayormente despejado con ambiente templado (datos ficticios de respaldo)',
      minima: '14 °C',
      maxima: '27 °C',
      tramos: [
        {
          nombre: 'Mañana',
          horario: '07:00 – 11:00',
          temperatura: '16 °C',
          condicion: 'Despejado y fresco',
          lluvia: '5 %',
          viento: '9 km/h',
          humedad: '58 %'
        },
        {
          nombre: 'Mediodía',
          horario: '11:00 – 15:00',
          temperatura: '25 °C',
          condicion: 'Soleado con brisa suave',
          lluvia: '5 %',
          viento: '14 km/h',
          humedad: '39 %'
        },
        {
          nombre: 'Tarde',
          horario: '15:00 – 19:00',
          temperatura: '27 °C',
          condicion: 'Parcialmente despejado',
          lluvia: '10 %',
          viento: '16 km/h',
          humedad: '36 %'
        },
        {
          nombre: 'Noche',
          horario: '19:00 – 23:00',
          temperatura: '18 °C',
          condicion: 'Sereno y templado',
          lluvia: '5 %',
          viento: '10 km/h',
          humedad: '54 %'
        }
      ],
      nota: 'Mañana fresca para chaqueta ligera temprano y ropa holgada después de las once. Hacia la noche el aire vuelve a sentirse tranquilo y despejado.'
    },
    noticias: {
      titulo: 'Noticias y artículos',
      introduccion:
        'Artículos ficticios de respaldo en tecnología, ciencia y sociedad.',
      articulos: [
        {
          destacado: true,
          categoria: 'Tecnología',
          autor: 'Zibix',
          numeroEdicion: 'Ed. 014',
          titulo:
            'Por qué los archivos de texto plano siguen siendo la apuesta más duradera',
          resumen:
            'Guardar apuntes y ediciones completas en formatos abiertos permite releerlos sin depender de programas cerrados.',
          secciones: [
            {
              subtitulo: 'Simplicidad como seguro de largo plazo',
              parrafos: [
                'Los documentos estructurados en texto abierto envejecen con una nobleza poco común: pesan poco, se respaldan fácil y permanecen legibles con el paso de los años.'
              ]
            }
          ],
          remate:
            'La herramienta más moderna no es la que añade más capas, sino la que sigue abriendo tus archivos diez años después.',
          apunteEditorial: {
            etiqueta: 'Opinión',
            texto:
              'Confiar la memoria escrita a un formato cerrado equivale a guardar fotografías en una caja cuya llave pertenece a otra empresa.',
            autor: 'Zibix'
          },
          fuente: 'Redacción ficticia de respaldo',
          imagen: null
        },
        {
          destacado: false,
          categoria: 'Sociedad',
          autor: 'Kragor',
          titulo: 'El regreso de los clubes de lectura de una sola mesa',
          resumen:
            'Pequeños grupos vecinales se reúnen cada quince días para comentar un cuento breve sin solemnidad.',
          secciones: [
            {
              subtitulo: 'Menos páginas, mejor conversación',
              parrafos: [
                'Con apenas seis sillas y lecturas cortas, las conversaciones recuperan un hilo común y cercano.'
              ]
            }
          ],
          remate:
            'Las historias rara vez pierden lectores; suelen perder fuerza cuando nadie se sienta a comentarlas sin prisa.',
          fuente: 'Crónica de respaldo',
          imagen: null
        },
        {
          destacado: false,
          categoria: 'Ciencia',
          autor: 'Zibix',
          titulo:
            'Cómo el diseño de los toldos de lona reduce el calor en patios interiores',
          resumen:
            'La sombra ventilada permite que el aire templado escape en lugar de acumularse bajo la cubierta.',
          secciones: [
            {
              subtitulo: 'Ventilación superior',
              parrafos: [
                'Un principio heredado de la arquitectura tradicional que mantiene luz suave y patios habitables durante todo el año.'
              ]
            }
          ],
          remate:
            'Muchos problemas térmicos urbanos encuentran respuesta en oficios de diseño anteriores a la electricidad.',
          fuente: 'Cuaderno técnico ficticio',
          imagen: null
        }
      ]
    },
    deportes: {
      titulo: 'Deportes',
      autor: 'Vrak',
      cronica: {
        titulo:
          'Cierre de fin de semana con temple en el diamante y gol tardío en el fútbol',
        parrafos: [
          'La jornada ficticia dejó una lección habitual en casi cualquier liga seria: cuando la presión aprieta, gana quien administra mejor los últimos minutos.'
        ]
      },
      resultados: [
        {
          competicion: 'Béisbol invernal (ejemplo)',
          estado: 'Final · 9 entradas',
          equipoLocal: 'Cañeros de la Villa',
          marcadorLocal: '4',
          equipoVisitante: 'Algodoneros del Norte',
          marcadorVisitante: '3',
          ganador: 'local',
          nota: 'Doble productor en la octava entrada definió el juego ficticio.'
        },
        {
          competicion: 'Fútbol regional (ejemplo)',
          estado: 'Final',
          equipoLocal: 'Atlético del Valle',
          marcadorLocal: '2',
          equipoVisitante: 'Puerto Viejo FC',
          marcadorVisitante: '2',
          ganador: 'empate',
          nota: 'Empate con dos anotaciones tardías del cuadro visitante.'
        }
      ],
      proximos: [
        {
          competicion: 'Béisbol invernal (ejemplo)',
          fechaHora: 'Martes · 19:30',
          equipoLocal: 'Cañeros de la Villa',
          equipoVisitante: 'Venados de la Costa',
          nota: 'Inicio de serie ficticia entre dos equipos parejos.'
        }
      ],
      apunteCronista: {
        etiqueta: 'Apunte del cronista',
        texto:
          'La semana deja tres focos abiertos para seguir con atención: el equilibrio del América en cierres cerrados, la capacidad del Real Madrid para destrabar partidos espesos y la valentía de Brighton al salir jugando desde atrás.',
        autor: 'Vrak'
      }
    },
    limitesConocimiento: {
      serie: 'Serie semanal · Límites del Conocimiento',
      entrega: 'Entrega 14',
      titulo: 'Lo que olvidamos sobre cómo recordar',
      subtitulo:
        'La memoria humana reconstruye cada escena en lugar de reproducir una copia exacta.',
      autor: 'Zibix',
      imagen: null,
      parrafos: [
        'Cada vez que evocamos una escena del pasado, la volvemos a armar con lo que sabemos y sentimos hoy. Por eso las cartas, las libretas y las crónicas fechadas conservan matices que el tiempo tiende a suavizar.'
      ],
      cita: 'Recordar no es reproducir una grabación fiel, sino volver a pintar un paisaje con los colores que tenemos a mano hoy.',
      puntos: [
        {
          titulo: 'El efecto de contar',
          descripcion:
            'Una anécdota repetida en sobremesa gana ritmo y deja atrás detalles secundarios.'
        },
        {
          titulo: 'El papel como testigo',
          descripcion:
            'Anotar una frase breve permite contrastar años después cómo cambió nuestra propia mirada.'
        }
      ],
      preguntasAbiertas: {
        titulo: 'Preguntas abiertas',
        texto:
          '¿Hasta qué punto confiamos en los recuerdos que más nos emocionan si son justamente los que más tendemos a retocar?'
      }
    },
    notaLigera: {
      categoria: 'Columna cultural',
      titulo: 'El arte perdido de reparar una silla que cojea',
      autor: 'Kragor',
      imagen: null,
      parrafos: [
        'La servilleta doblada debajo de la pata resuelve la cena de hoy, pero nivelar la madera de una vez regala años de tranquilidad.'
      ],
      apunteEditorial: {
        etiqueta: 'Dato al margen',
        texto:
          'La ley de la servilleta doblada también aplica a los pendientes digitales: muchos parches temporales duran más que el proyecto original.',
        autor: 'Kragor'
      }
    },
    trivia: {
      pregunta:
        '¿Qué ciudad portuaria del norte de Sinaloa sirve de entrada natural a la bahía de Ohuira y se ubica a pocos minutos de Los Mochis?',
      respuesta: 'Topolobampo',
      nota: 'Fundado en el siglo XIX, Topolobampo es conocido por su bahía, su malecón y su vínculo histórico con el ferrocarril regional.'
    }
  };

  var currentEdition = null;
  var currentRoute = 'portada';
  var ignoreNextHash = false;

  var contentEl = document.getElementById('edition-content');
  var editionTypeEl = document.getElementById('edition-type');
  var editionDateEl = document.getElementById('edition-date');
  var archiveControlEl = document.getElementById('archive-control');
  var archiveSelectEl = document.getElementById('archive-select');
  var themeToggleEl = document.getElementById('theme-toggle');
  var themeLabelEl = document.getElementById('theme-toggle-label');

  /* ------------------------------------------------------------------------
     Utilidades seguras de DOM, URLs y lectura
     ------------------------------------------------------------------------ */

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) {
      node.className = className;
    }
    if (typeof text === 'string') {
      node.textContent = text;
    }
    return node;
  }

  function withCacheBust(url) {
    var sep = url.indexOf('?') === -1 ? '?' : '&';
    return url + sep + 'v=' + Date.now();
  }

  function isSafeHttpsUrl(value) {
    return typeof value === 'string' && /^https:\/\//i.test(value.trim());
  }

  function isSafeHttpUrl(value) {
    return typeof value === 'string' && /^https?:\/\//i.test(value.trim());
  }

  function isSafeRelativeJsonUrl(value) {
    if (typeof value !== 'string') {
      return false;
    }
    var trimmed = value.trim();
    if (!trimmed || trimmed.indexOf('..') !== -1) {
      return false;
    }
    return /^\.\/data\/[a-zA-Z0-9/_-]+\.json$/.test(trimmed);
  }

  function isSafeRouteHash(value) {
    return (
      typeof value === 'string' &&
      /^#[a-zA-Z][a-zA-Z0-9/_-]*$/.test(value.trim())
    );
  }

  function getBylineText(obj) {
    if (!obj) {
      return '';
    }
    var author = obj.firma || obj.autor || '';
    if (!author) {
      return '';
    }
    return /^por\s+/i.test(author) ? author : 'Por ' + author;
  }

  function countWords(val) {
    if (!val) {
      return 0;
    }
    if (Array.isArray(val)) {
      var total = 0;
      for (var i = 0; i < val.length; i++) {
        total += countWords(val[i]);
      }
      return total;
    }
    if (typeof val === 'object') {
      var sum = 0;
      for (var k in val) {
        if (Object.prototype.hasOwnProperty.call(val, k)) {
          if (k === 'parrafos' || k === 'cuerpo' || k === 'resumen' || k === 'texto') {
            sum += countWords(val[k]);
          }
        }
      }
      return sum;
    }
    var matches = String(val).trim().match(/\S+/g);
    return matches ? matches.length : 0;
  }

  function estimateReadingMinutes(article) {
    var words = countWords(article && article.resumen);
    if (article && Array.isArray(article.secciones)) {
      for (var i = 0; i < article.secciones.length; i++) {
        words += countWords(article.secciones[i]);
      }
    } else if (article) {
      words += countWords(article.parrafos || article.cuerpo);
    }
    return Math.max(1, Math.round(words / 220));
  }

  function appendMetaLine(parent, parts) {
    var cleanParts = [];
    for (var i = 0; i < parts.length; i++) {
      if (parts[i] && String(parts[i]).trim() !== '') {
        cleanParts.push(String(parts[i]).trim());
      }
    }
    for (var j = 0; j < cleanParts.length; j++) {
      if (j > 0) {
        var sep = el('span', 'meta-sep', '·');
        sep.setAttribute('aria-hidden', 'true');
        parent.appendChild(sep);
      }
      parent.appendChild(document.createTextNode(cleanParts[j]));
    }
  }

  function extractYouTubeId(url) {
    if (typeof url !== 'string') {
      return '';
    }
    var trimmed = url.trim();
    var patterns = [
      /(?:youtube\.com|youtube-nocookie\.com)\/embed\/([a-zA-Z0-9_-]{11})/i,
      /youtube\.com\/watch\?(?:[^#]*&)?v=([a-zA-Z0-9_-]{11})/i,
      /youtube\.com\/shorts\/([a-zA-Z0-9_-]{11})/i,
      /youtu\.be\/([a-zA-Z0-9_-]{11})/i
    ];
    for (var i = 0; i < patterns.length; i++) {
      var m = trimmed.match(patterns[i]);
      if (m && m[1]) {
        return m[1];
      }
    }
    return '';
  }

  function createExternalLink(label, url, className) {
    var a = el('a', className || 'source-link', label);
    a.href = url.trim();
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    return a;
  }

  /* ------------------------------------------------------------------------
     Progreso de lectura por edición (localStorage)
     ------------------------------------------------------------------------ */

  function readStore() {
    try {
      var raw = localStorage.getItem(READ_STORAGE_KEY);
      var parsed = raw ? JSON.parse(raw) : {};
      return parsed && typeof parsed === 'object' ? parsed : {};
    } catch (e) {
      return {};
    }
  }

  function markRouteRead(editionId, routeKey) {
    if (!editionId || !routeKey) {
      return;
    }
    try {
      var store = readStore();
      if (!store[editionId] || typeof store[editionId] !== 'object') {
        store[editionId] = {};
      }
      store[editionId][routeKey] = Date.now();

      var keys = Object.keys(store);
      if (keys.length > MAX_TRACKED_EDITIONS) {
        keys.sort(function (a, b) {
          var aVals = Object.values(store[a] || {});
          var bVals = Object.values(store[b] || {});
          var aMax = aVals.length ? Math.max.apply(null, aVals) : 0;
          var bMax = bVals.length ? Math.max.apply(null, bVals) : 0;
          return aMax - bMax;
        });
        while (keys.length > MAX_TRACKED_EDITIONS) {
          var oldest = keys.shift();
          delete store[oldest];
        }
      }
      localStorage.setItem(READ_STORAGE_KEY, JSON.stringify(store));
    } catch (e) {
      /* Ignorar si localStorage no está disponible */
    }
  }

  function isRouteRead(editionId, routeKey) {
    if (!editionId || !routeKey) {
      return false;
    }
    var store = readStore();
    return Boolean(store[editionId] && store[editionId][routeKey]);
  }

  /* ------------------------------------------------------------------------
     Rutas y secuencia de páginas
     ------------------------------------------------------------------------ */

  function getArticles(edition) {
    return edition &&
      edition.noticias &&
      Array.isArray(edition.noticias.articulos)
      ? edition.noticias.articulos.filter(function (a) {
          return a && a.titulo;
        })
      : [];
  }

  function parseRouteFromHash(hashValue, edition) {
    var raw = String(hashValue || '').replace(/^#/, '').trim();
    if (!raw || raw === 'contenido-principal') {
      return 'portada';
    }

    var artMatch = raw.match(/^articulo\/(\d+)$/);
    if (artMatch) {
      var n = parseInt(artMatch[1], 10);
      var arts = getArticles(edition);
      if (n >= 1 && n <= arts.length) {
        return 'articulo/' + n;
      }
      return 'noticias';
    }

    var valid = [
      'portada',
      'clima',
      'noticias',
      'deportes',
      'limites',
      'nota-ligera',
      'trivia'
    ];
    if (valid.indexOf(raw) !== -1) {
      return raw;
    }
    return 'portada';
  }

  function buildPageSequence(edition) {
    var pages = [];
    if (edition.apertura) {
      pages.push({
        key: 'portada',
        hash: '#portada',
        navSection: 'portada',
        kicker: 'Inicio',
        title: edition.apertura.titulo || 'Portada',
        label: 'Portada'
      });
    }
    if (edition.clima) {
      pages.push({
        key: 'clima',
        hash: '#clima',
        navSection: 'clima',
        kicker: 'Pronóstico local',
        title: edition.clima.ciudad || 'Clima en Los Mochis',
        label: 'Clima'
      });
    }
    var arts = getArticles(edition);
    if (arts.length > 0) {
      pages.push({
        key: 'noticias',
        hash: '#noticias',
        navSection: 'noticias',
        kicker: arts.length + ' notas de hoy',
        title: (edition.noticias && edition.noticias.titulo) || 'Noticias y artículos',
        label: 'Noticias'
      });
      for (var i = 0; i < arts.length; i++) {
        pages.push({
          key: 'articulo/' + (i + 1),
          hash: '#articulo/' + (i + 1),
          navSection: 'noticias',
          kicker: (arts[i].categoria || 'Artículo') + ' · ' + (i + 1) + '/' + arts.length,
          title: arts[i].titulo,
          label: 'Artículo ' + (i + 1),
          meta: estimateReadingMinutes(arts[i]) + ' min'
        });
      }
    }
    if (edition.deportes) {
      pages.push({
        key: 'deportes',
        hash: '#deportes',
        navSection: 'deportes',
        kicker: 'Deportes',
        title:
          (edition.deportes.cronica && edition.deportes.cronica.titulo) ||
          'Crónica deportiva',
        label: 'Deportes'
      });
    }
    if (edition.limitesConocimiento) {
      pages.push({
        key: 'limites',
        hash: '#limites',
        navSection: 'limites',
        kicker: edition.limitesConocimiento.entrega || 'Serie semanal',
        title: edition.limitesConocimiento.titulo || 'Límites del Conocimiento',
        label: 'Límites'
      });
    }
    if (edition.notaLigera) {
      pages.push({
        key: 'nota-ligera',
        hash: '#nota-ligera',
        navSection: 'nota-ligera',
        kicker: edition.notaLigera.categoria || 'Columna cultural',
        title: edition.notaLigera.titulo || 'Nota Ligera',
        label: 'Nota Ligera'
      });
    }
    if (edition.trivia && edition.trivia.pregunta && edition.trivia.respuesta) {
      pages.push({
        key: 'trivia',
        hash: '#trivia',
        navSection: 'trivia',
        kicker: 'Para cerrar',
        title: 'Trivia de la edición',
        label: 'Trivia'
      });
    }
    return pages;
  }

  function findPageIndex(pages, key) {
    for (var i = 0; i < pages.length; i++) {
      if (pages[i].key === key) {
        return i;
      }
    }
    return -1;
  }

  function navigateTo(hash) {
    if (!isSafeRouteHash(hash)) {
      return;
    }
    if (window.location.hash === hash) {
      renderCurrentRoute(true);
      return;
    }
    window.location.hash = hash;
  }

  function updateNavHighlight(routeKey) {
    var navTarget = routeKey.indexOf('articulo/') === 0 ? 'noticias' : routeKey;
    var links = document.querySelectorAll('.nav-link');
    for (var i = 0; i < links.length; i++) {
      var section = links[i].getAttribute('data-section');
      var isActive = section === navTarget;
      links[i].classList.toggle('is-active', isActive);
      if (isActive) {
        links[i].setAttribute('aria-current', 'page');
      } else {
        links[i].removeAttribute('aria-current');
      }
    }
  }

  /* ------------------------------------------------------------------------
     Componentes reutilizables
     ------------------------------------------------------------------------ */

  function syncArchiveDropdown(url) {
    if (!archiveSelectEl) {
      return;
    }
    var opts = archiveSelectEl.options;
    for (var i = 0; i < opts.length; i++) {
      if (opts[i].value === url) {
        archiveSelectEl.selectedIndex = i;
        return;
      }
    }
  }

  function buildInteractiveLink(label, item, className) {
    var anchor = el('a', className || '', label);

    if (item && isSafeRelativeJsonUrl(item.archivo)) {
      var targetJson = item.archivo.trim();
      anchor.href = '#portada';
      anchor.addEventListener('click', function (ev) {
        ev.preventDefault();
        syncArchiveDropdown(targetJson);
        loadEdition(targetJson, true);
      });
      return anchor;
    }

    if (item && isSafeRouteHash(item.seccion)) {
      anchor.href = item.seccion.trim();
      return anchor;
    }

    return null;
  }

  function buildFigure(imageData) {
    var url = '';
    var alt = 'Fotografía de la edición';
    var pie = '';
    var credito = '';

    if (typeof imageData === 'string') {
      url = imageData;
    } else if (imageData && typeof imageData === 'object') {
      url = imageData.url || '';
      alt = imageData.alt || imageData.pie || alt;
      pie = imageData.pie || '';
      credito = imageData.credito || '';
    }

    if (!isSafeHttpsUrl(url)) {
      return null;
    }

    var figure = el('figure', 'editorial-figure');
    var img = document.createElement('img');
    img.className = 'editorial-figure-img';
    img.src = url.trim();
    img.alt = alt;
    img.loading = 'lazy';
    img.decoding = 'async';
    img.setAttribute('referrerpolicy', 'no-referrer');
    img.addEventListener('error', function () {
      figure.hidden = true;
      figure.style.display = 'none';
    });
    figure.appendChild(img);

    if (pie || credito) {
      var caption = el('figcaption', 'editorial-figcaption');
      if (pie) {
        caption.appendChild(document.createTextNode(pie));
      }
      if (pie && credito) {
        var sep = el('span', 'meta-sep', '·');
        sep.setAttribute('aria-hidden', 'true');
        caption.appendChild(sep);
      }
      if (credito) {
        caption.appendChild(el('span', 'editorial-figcaption-credit', credito));
      }
      figure.appendChild(caption);
    }

    return figure;
  }

  function buildVideoEmbed(videoData) {
    if (!videoData || typeof videoData !== 'object') {
      return null;
    }

    var ytId = '';
    if (typeof videoData.youtubeId === 'string' && /^[a-zA-Z0-9_-]{11}$/.test(videoData.youtubeId)) {
      ytId = videoData.youtubeId;
    } else if (videoData.url) {
      ytId = extractYouTubeId(videoData.url);
    }

    if (!ytId) {
      if (isSafeHttpUrl(videoData.url)) {
        var linkCard = el('aside', 'sidebar-card');
        linkCard.appendChild(el('p', 'sidebar-card-label', 'Video relacionado'));
        linkCard.appendChild(
          createExternalLink(
            videoData.titulo || 'Ver video en fuente externa ↗',
            videoData.url,
            'sidebar-link'
          )
        );
        return linkCard;
      }
      return null;
    }

    var wrapper = el('figure', 'video-card');
    var frameWrap = el('div', 'video-frame-wrap');
    var facade = el('button', 'video-facade');
    facade.type = 'button';
    facade.setAttribute(
      'aria-label',
      'Reproducir video: ' + (videoData.titulo || 'Video relacionado')
    );

    var thumb = document.createElement('img');
    thumb.className = 'video-thumb';
    thumb.src = 'https://i.ytimg.com/vi/' + ytId + '/hqdefault.jpg';
    thumb.alt = videoData.titulo || 'Miniatura del video';
    thumb.loading = 'lazy';
    thumb.decoding = 'async';
    thumb.addEventListener('error', function () {
      thumb.hidden = true;
    });
    facade.appendChild(thumb);

    var playBadge = el('span', 'video-play-btn');
    playBadge.setAttribute('aria-hidden', 'true');
    playBadge.textContent = '▶';
    facade.appendChild(playBadge);

    facade.addEventListener('click', function () {
      var iframe = document.createElement('iframe');
      iframe.className = 'video-frame';
      iframe.src =
        'https://www.youtube-nocookie.com/embed/' + ytId + '?autoplay=1&rel=0';
      iframe.title = videoData.titulo || 'Video de YouTube';
      iframe.loading = 'lazy';
      iframe.allow =
        'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      iframe.allowFullscreen = true;
      frameWrap.replaceChild(iframe, facade);
    });

    frameWrap.appendChild(facade);
    wrapper.appendChild(frameWrap);

    if (videoData.titulo || videoData.canal) {
      var cap = el('figcaption', 'video-caption');
      if (videoData.titulo) {
        cap.appendChild(document.createTextNode(videoData.titulo));
      }
      if (videoData.titulo && videoData.canal) {
        var sep = el('span', 'meta-sep', '·');
        sep.setAttribute('aria-hidden', 'true');
        cap.appendChild(sep);
      }
      if (videoData.canal) {
        cap.appendChild(el('span', 'video-caption-credit', videoData.canal));
      }
      wrapper.appendChild(cap);
    }

    return wrapper;
  }

  function buildParagraphs(parrafos, className) {
    var wrapper = el('div', className || 'prose-body');
    var items = Array.isArray(parrafos)
      ? parrafos
      : typeof parrafos === 'string'
        ? [parrafos]
        : [];
    for (var i = 0; i < items.length; i++) {
      if (items[i]) {
        wrapper.appendChild(el('p', '', String(items[i])));
      }
    }
    return wrapper;
  }

  function buildEditorialNote(noteData, defaultLabel) {
    if (!noteData || !noteData.texto) {
      return null;
    }

    var box = el('aside', 'editorial-note');
    var labelText = noteData.etiqueta || defaultLabel || 'Apunte editorial';
    box.appendChild(el('p', 'editorial-note-label', labelText));
    box.appendChild(el('p', 'editorial-note-text', noteData.texto));

    var byline = getBylineText(noteData);
    if (byline) {
      box.appendChild(el('p', 'editorial-note-author', byline));
    }

    return box;
  }

  function buildRelatedLink(rel) {
    if (!rel || !rel.texto) {
      return null;
    }
    var linkEl = buildInteractiveLink(rel.texto, rel, 'related-anchor');
    if (!linkEl) {
      return null;
    }
    var row = el('p', 'related-link-row');
    row.appendChild(
      el('span', 'related-label', (rel.etiqueta || 'Relacionado') + ':')
    );
    row.appendChild(linkEl);
    return row;
  }

  function buildSourceRow(fuenteNombre, fuenteUrl) {
    if (!fuenteNombre && !isSafeHttpUrl(fuenteUrl)) {
      return null;
    }
    var row = el('p', 'news-source');
    row.appendChild(document.createTextNode('Fuente: '));
    var label = fuenteNombre || 'Ver noticia original';
    if (isSafeHttpUrl(fuenteUrl)) {
      row.appendChild(createExternalLink(label + ' ↗', fuenteUrl, 'source-link'));
    } else {
      row.appendChild(document.createTextNode(label));
    }
    return row;
  }

  function buildFollowUpBox(items) {
    if (!Array.isArray(items) || items.length === 0) {
      return null;
    }

    var maxItems = Math.min(items.length, 3);
    var box = el('aside', 'sidebar-card follow-up-sidebar');
    box.setAttribute('aria-label', 'En seguimiento');
    box.appendChild(el('p', 'sidebar-card-label', 'En seguimiento'));

    var list = el('ul', 'follow-up-list');
    var added = 0;

    for (var i = 0; i < maxItems; i++) {
      var item = items[i];
      if (!item || !item.titulo) {
        continue;
      }
      var li = el('li', 'follow-up-item');
      if (item.nota) {
        li.appendChild(document.createTextNode(item.nota + ' '));
      }
      var linkEl = buildInteractiveLink(item.titulo, item, 'follow-up-link');
      if (linkEl) {
        li.appendChild(linkEl);
      } else {
        li.appendChild(document.createTextNode(item.titulo));
      }
      list.appendChild(li);
      added++;
    }

    if (added === 0) {
      return null;
    }

    box.appendChild(list);
    return box;
  }

  function buildWeatherMiniCard(clima) {
    if (!clima) {
      return null;
    }
    var card = el('aside', 'sidebar-card');
    card.appendChild(el('p', 'sidebar-card-label', 'Clima local'));
    card.appendChild(
      el('h3', 'sidebar-card-title', clima.ciudad || 'Los Mochis, Sinaloa')
    );

    if (clima.minima || clima.maxima) {
      var range = el('p', 'sidebar-weather-range');
      if (clima.minima) {
        range.appendChild(document.createTextNode('Mín '));
        range.appendChild(el('strong', '', clima.minima));
      }
      if (clima.minima && clima.maxima) {
        var sep = el('span', 'meta-sep', '·');
        sep.setAttribute('aria-hidden', 'true');
        range.appendChild(sep);
      }
      if (clima.maxima) {
        range.appendChild(document.createTextNode('Máx '));
        range.appendChild(el('strong', '', clima.maxima));
      }
      card.appendChild(range);
    }

    if (clima.resumen) {
      card.appendChild(el('p', 'sidebar-weather-summary', clima.resumen));
    }

    var link = el('a', 'sidebar-link', 'Ver pronóstico por tramo →');
    link.href = '#clima';
    card.appendChild(link);
    return card;
  }

  function buildArticleBody(article, bodyClass) {
    var wrapper = el('div', bodyClass || 'prose-body');

    if (Array.isArray(article.secciones) && article.secciones.length > 0) {
      for (var i = 0; i < article.secciones.length; i++) {
        var sub = article.secciones[i];
        if (!sub) {
          continue;
        }
        if (sub.subtitulo) {
          wrapper.appendChild(el('h3', 'article-subheading', sub.subtitulo));
        }
        var subParagraphs = Array.isArray(sub.parrafos)
          ? sub.parrafos
          : sub.texto
            ? [sub.texto]
            : [];
        for (var j = 0; j < subParagraphs.length; j++) {
          if (subParagraphs[j]) {
            wrapper.appendChild(el('p', '', String(subParagraphs[j])));
          }
        }
      }
      return wrapper;
    }

    if (article.cuerpo) {
      return buildParagraphs(article.cuerpo, bodyClass || 'prose-body');
    }
    if (article.parrafos) {
      return buildParagraphs(article.parrafos, bodyClass || 'prose-body');
    }

    return null;
  }

  function buildChooserCard(page, editionId) {
    var isRead = isRouteRead(editionId, page.key);
    var card = el('a', 'chooser-card' + (isRead ? ' is-read' : ''));
    card.href = page.hash;

    var top = el('div', 'article-card-top');
    top.appendChild(el('span', 'chooser-card-kicker', page.kicker || page.label));
    if (isRead) {
      top.appendChild(el('span', 'read-badge', 'Leído'));
    }
    card.appendChild(top);

    card.appendChild(el('h4', 'chooser-card-title', page.title));

    if (page.meta) {
      card.appendChild(el('p', 'chooser-card-meta', page.meta));
    }

    return card;
  }

  function buildNextPager(edition, routeKey, customSuggestions, headingText) {
    var pages = buildPageSequence(edition);
    var idx = findPageIndex(pages, routeKey);
    var wrapper = el('nav', 'pager-section');
    wrapper.setAttribute('aria-label', 'Navegación entre páginas');

    if (idx !== -1) {
      var prevPage = idx > 0 ? pages[idx - 1] : null;
      var nextPage = idx < pages.length - 1 ? pages[idx + 1] : null;

      var row = el('div', 'pager-row');

      if (prevPage) {
        var prevBtn = el('a', 'pager-btn is-prev');
        prevBtn.href = prevPage.hash;
        prevBtn.appendChild(el('span', 'pager-btn-label', '← Anterior'));
        prevBtn.appendChild(el('span', 'pager-btn-title', prevPage.label));
        row.appendChild(prevBtn);
      } else {
        var prevPlaceholder = el('div', 'pager-btn is-disabled');
        prevPlaceholder.setAttribute('aria-hidden', 'true');
        row.appendChild(prevPlaceholder);
      }

      if (nextPage) {
        var nextBtn = el('a', 'pager-btn is-next');
        nextBtn.href = nextPage.hash;
        nextBtn.appendChild(el('span', 'pager-btn-label', 'Siguiente →'));
        nextBtn.appendChild(el('span', 'pager-btn-title', nextPage.label));
        row.appendChild(nextBtn);
      } else {
        var homeBtn = el('a', 'pager-btn is-next');
        homeBtn.href = '#portada';
        homeBtn.appendChild(el('span', 'pager-btn-label', 'Volver al inicio →'));
        homeBtn.appendChild(el('span', 'pager-btn-title', 'Portada'));
        row.appendChild(homeBtn);
      }

      wrapper.appendChild(row);
    }

    var choices = Array.isArray(customSuggestions) ? customSuggestions.slice() : [];
    if (choices.length === 0) {
      var unread = [];
      var fallback = [];
      for (var i = 0; i < pages.length; i++) {
        if (pages[i].key === routeKey || pages[i].key === 'noticias') {
          continue;
        }
        if (isRouteRead(edition.id, pages[i].key)) {
          fallback.push(pages[i]);
        } else {
          unread.push(pages[i]);
        }
      }
      choices = unread.concat(fallback).slice(0, 3);
    }

    if (choices.length > 0) {
      var chooser = el('div', 'chooser-block');
      chooser.appendChild(
        el('h3', 'chooser-heading', headingText || '¿Qué te apetece leer ahora?')
      );
      var grid = el('div', 'chooser-grid');
      for (var j = 0; j < choices.length; j++) {
        grid.appendChild(buildChooserCard(choices[j], edition.id));
      }
      chooser.appendChild(grid);
      wrapper.appendChild(chooser);
    }

    return wrapper;
  }

  /* ------------------------------------------------------------------------
     Vistas de cada página
     ------------------------------------------------------------------------ */

  function renderPortada(edition) {
    var apertura = edition.apertura;
    var page = el('div', 'edition-page page-enter');
    var layout = el('div', 'page-layout');

    var main = el('article', 'page-main');
    if (apertura.titulo) {
      main.appendChild(el('h2', 'portada-headline', apertura.titulo));
    }
    if (apertura.bajada) {
      main.appendChild(el('p', 'portada-deck', apertura.bajada));
    }

    var bylineParts = ['Portada'];
    if (apertura.numeroEdicion || edition.numeroEdicion) {
      bylineParts.push(apertura.numeroEdicion || edition.numeroEdicion);
    }
    var authorLine = getBylineText(apertura);
    if (authorLine) {
      bylineParts.push(authorLine);
    }
    var byline = el('p', 'portada-byline');
    appendMetaLine(byline, bylineParts);
    main.appendChild(byline);

    if (apertura.parrafos) {
      main.appendChild(
        buildParagraphs(apertura.parrafos, 'prose-body prose-dropcap')
      );
    }

    var noteBox = buildEditorialNote(
      apertura.apunteEditorial,
      'Apunte editorial'
    );
    if (noteBox) {
      main.appendChild(noteBox);
    }
    layout.appendChild(main);

    var sidebar = el('aside', 'page-sidebar');
    var fig = buildFigure(apertura.imagen);
    if (fig) {
      sidebar.appendChild(fig);
    }
    var video = buildVideoEmbed(apertura.video);
    if (video) {
      sidebar.appendChild(video);
    }
    var miniWeather = buildWeatherMiniCard(edition.clima);
    if (miniWeather) {
      sidebar.appendChild(miniWeather);
    }
    var followUp = buildFollowUpBox(edition.enSeguimiento);
    if (followUp) {
      sidebar.appendChild(followUp);
    }
    if (sidebar.childNodes.length > 0) {
      layout.appendChild(sidebar);
    } else {
      layout.classList.add('is-single');
    }

    page.appendChild(layout);

    var pages = buildPageSequence(edition);
    var startSuggestions = pages.filter(function (p) {
      return p.key !== 'portada' && p.key !== 'noticias';
    });
    var picked = startSuggestions.slice(0, 6);
    page.appendChild(
      buildNextPager(edition, 'portada', picked, 'Elige por dónde empezar esta edición')
    );

    return page;
  }

  function renderClima(edition) {
    var clima = edition.clima;
    var page = el('div', 'edition-page page-enter');

    var header = el('div', 'section-header');
    var kicker = el('p', 'section-kicker');
    appendMetaLine(kicker, ['Pronóstico del día', getBylineText(clima)]);
    header.appendChild(kicker);
    header.appendChild(el('h2', 'section-title', clima.ciudad || 'Clima'));
    if (clima.resumen) {
      header.appendChild(el('p', 'section-intro', clima.resumen));
    }
    page.appendChild(header);

    var layout = el('div', 'page-layout');
    var main = el('div', 'page-main');

    var card = el('div', 'weather-card');
    if (Array.isArray(clima.tramos) && clima.tramos.length > 0) {
      var grid = el('div', 'weather-grid weather-grid-2col');
      for (var i = 0; i < clima.tramos.length; i++) {
        var tramo = clima.tramos[i];
        var slot = el('article', 'weather-slot');
        slot.appendChild(el('h3', 'weather-slot-name', tramo.nombre || ''));
        if (tramo.horario) {
          slot.appendChild(el('p', 'weather-slot-time', tramo.horario));
        }
        slot.appendChild(el('p', 'weather-slot-temp', tramo.temperatura || '—'));
        if (tramo.condicion) {
          slot.appendChild(el('p', 'weather-slot-condition', tramo.condicion));
        }

        var metrics = el('ul', 'weather-slot-metrics');
        if (tramo.lluvia) {
          metrics.appendChild(el('li', '', 'Lluvia: ' + tramo.lluvia));
        }
        if (tramo.viento) {
          metrics.appendChild(el('li', '', 'Viento: ' + tramo.viento));
        }
        if (tramo.humedad) {
          metrics.appendChild(el('li', '', 'Humedad: ' + tramo.humedad));
        }
        slot.appendChild(metrics);
        grid.appendChild(slot);
      }
      card.appendChild(grid);
    }
    main.appendChild(card);
    layout.appendChild(main);

    var sidebar = el('aside', 'page-sidebar');
    if (clima.minima || clima.maxima) {
      var rangeCard = el('div', 'sidebar-card');
      rangeCard.appendChild(el('p', 'sidebar-card-label', 'Rango térmico'));
      var rangeText = el('p', 'sidebar-weather-range is-large');
      if (clima.minima) {
        rangeText.appendChild(document.createTextNode('Mín '));
        rangeText.appendChild(el('strong', '', clima.minima));
      }
      if (clima.minima && clima.maxima) {
        var sep = el('span', 'meta-sep', '·');
        sep.setAttribute('aria-hidden', 'true');
        rangeText.appendChild(sep);
      }
      if (clima.maxima) {
        rangeText.appendChild(document.createTextNode('Máx '));
        rangeText.appendChild(el('strong', '', clima.maxima));
      }
      rangeCard.appendChild(rangeText);
      sidebar.appendChild(rangeCard);
    }

    var practicalNote =
      typeof clima.nota === 'string'
        ? clima.nota
        : clima.comentario && typeof clima.comentario.texto === 'string'
          ? clima.comentario.texto
          : '';
    if (practicalNote) {
      sidebar.appendChild(
        buildEditorialNote(
          { etiqueta: 'Panorama del día', texto: practicalNote, autor: clima.autor },
          'Panorama del día'
        )
      );
    }

    layout.appendChild(sidebar);
    page.appendChild(layout);
    page.appendChild(buildNextPager(edition, 'clima'));

    return page;
  }

  function renderNoticiasIndex(edition) {
    var noticias = edition.noticias || {};
    var articulos = getArticles(edition);
    var page = el('div', 'edition-page page-enter');

    var header = el('div', 'section-header article-index-header');
    var readCount = 0;
    for (var r = 0; r < articulos.length; r++) {
      if (isRouteRead(edition.id, 'articulo/' + (r + 1))) {
        readCount++;
      }
    }

    var kickerRow = el('div', 'article-index-kicker-row');
    kickerRow.appendChild(
      el('p', 'section-kicker', 'Selecciona un artículo para leerlo en su propia página')
    );
    if (articulos.length > 0) {
      kickerRow.appendChild(
        el('span', 'progress-pill', readCount + ' de ' + articulos.length + ' leídos')
      );
    }
    header.appendChild(kickerRow);

    header.appendChild(
      el('h2', 'section-title', noticias.titulo || 'Noticias y artículos')
    );
    if (noticias.introduccion) {
      header.appendChild(el('p', 'section-intro', noticias.introduccion));
    }
    page.appendChild(header);

    var grid = el('div', 'article-cards-grid');
    for (var i = 0; i < articulos.length; i++) {
      var art = articulos[i];
      var routeKey = 'articulo/' + (i + 1);
      var isRead = isRouteRead(edition.id, routeKey);

      var card = el(
        'a',
        'article-card' +
          (art.destacado ? ' is-featured' : '') +
          (isRead ? ' is-read' : '')
      );
      card.href = '#' + routeKey;

      var top = el('div', 'article-card-top');
      var meta = el('p', 'article-card-meta');
      appendMetaLine(meta, [
        art.categoria,
        getBylineText(art),
        estimateReadingMinutes(art) + ' min'
      ]);
      top.appendChild(meta);
      if (isRead) {
        top.appendChild(el('span', 'read-badge', 'Leído'));
      }
      card.appendChild(top);

      card.appendChild(el('h3', 'article-card-title', art.titulo || ''));
      if (art.resumen) {
        card.appendChild(el('p', 'article-card-summary', art.resumen));
      }

      var footer = el('div', 'article-card-footer');
      footer.appendChild(
        el('span', 'article-card-source', art.fuente || 'Redacción')
      );
      footer.appendChild(el('span', 'article-card-cta', 'Leer artículo →'));
      card.appendChild(footer);

      grid.appendChild(card);
    }

    page.appendChild(grid);
    page.appendChild(
      buildNextPager(edition, 'noticias', [], 'Otras secciones de esta edición')
    );

    return page;
  }

  function renderArticuloDetalle(edition, indexOneBased) {
    var articulos = getArticles(edition);
    var art = articulos[indexOneBased - 1];
    if (!art) {
      return renderNoticiasIndex(edition);
    }

    var routeKey = 'articulo/' + indexOneBased;
    var page = el('div', 'edition-page page-enter');

    var navBar = el('div', 'article-nav-bar');
    var backLink = el('a', 'article-back-link', '← Todas las noticias');
    backLink.href = '#noticias';
    navBar.appendChild(backLink);
    navBar.appendChild(
      el(
        'span',
        'article-counter',
        'Artículo ' + indexOneBased + ' de ' + articulos.length
      )
    );
    page.appendChild(navBar);

    var layout = el('div', 'page-layout');
    var main = el('article', 'page-main');

    var meta = el('p', 'news-meta');
    appendMetaLine(meta, [
      art.categoria,
      art.numeroEdicion || edition.numeroEdicion,
      getBylineText(art),
      estimateReadingMinutes(art) + ' min de lectura'
    ]);
    main.appendChild(meta);

    main.appendChild(el('h2', 'article-detail-title', art.titulo || ''));
    if (art.resumen) {
      main.appendChild(el('p', 'article-detail-summary', art.resumen));
    }

    var body = buildArticleBody(art, 'prose-body prose-dropcap');
    if (body) {
      main.appendChild(body);
    }

    if (art.remate) {
      main.appendChild(el('p', 'article-remate', art.remate));
    }

    var rel = buildRelatedLink(art.relacionado);
    if (rel) {
      main.appendChild(rel);
    }
    layout.appendChild(main);

    var sidebar = el('aside', 'page-sidebar');
    var fig = buildFigure(art.imagen);
    if (fig) {
      sidebar.appendChild(fig);
    }
    var video = buildVideoEmbed(art.video);
    if (video) {
      sidebar.appendChild(video);
    }

    var infoCard = el('div', 'sidebar-card');
    infoCard.appendChild(el('p', 'sidebar-card-label', 'Ficha de lectura'));
    var srcRow = buildSourceRow(art.fuente, art.fuenteUrl);
    if (srcRow) {
      infoCard.appendChild(srcRow);
    }
    var extra = el('p', 'sidebar-meta-item');
    appendMetaLine(extra, [
      art.categoria || 'Actualidad',
      estimateReadingMinutes(art) + ' min'
    ]);
    infoCard.appendChild(extra);
    sidebar.appendChild(infoCard);

    var noteBox = buildEditorialNote(art.apunteEditorial, 'Opinión');
    if (noteBox) {
      sidebar.appendChild(noteBox);
    }

    layout.appendChild(sidebar);
    page.appendChild(layout);

    var pages = buildPageSequence(edition);
    var unreadOthers = [];
    var readOthers = [];
    for (var i = 0; i < pages.length; i++) {
      var p = pages[i];
      if (p.key === routeKey || p.key === 'portada' || p.key === 'noticias') {
        continue;
      }
      if (isRouteRead(edition.id, p.key)) {
        readOthers.push(p);
      } else {
        unreadOthers.push(p);
      }
    }
    var suggestions = unreadOthers.concat(readOthers).slice(0, 3);
    page.appendChild(
      buildNextPager(edition, routeKey, suggestions, 'Elige qué leer después')
    );

    return page;
  }

  function renderDeportes(edition) {
    var deportes = edition.deportes;
    var page = el('div', 'edition-page page-enter');

    var header = el('div', 'section-header');
    header.appendChild(
      el('p', 'section-kicker', getBylineText(deportes) || 'Crónica deportiva')
    );
    header.appendChild(
      el('h2', 'section-title', deportes.titulo || 'Deportes')
    );
    page.appendChild(header);

    var layout = el('div', 'page-layout');
    var main = el('div', 'page-main');

    if (deportes.cronica && (deportes.cronica.titulo || deportes.cronica.parrafos)) {
      var chronicle = el('article', 'sports-chronicle');
      if (deportes.cronica.titulo) {
        chronicle.appendChild(
          el('h3', 'sports-chronicle-title', deportes.cronica.titulo)
        );
      }
      if (deportes.cronica.parrafos) {
        chronicle.appendChild(
          buildParagraphs(deportes.cronica.parrafos, 'prose-body prose-dropcap')
        );
      }
      main.appendChild(chronicle);
    }

    if (Array.isArray(deportes.resultados) && deportes.resultados.length > 0) {
      var resGroup = el('div', 'sports-group');
      resGroup.appendChild(
        el('h3', 'sports-subsection-title', 'Resultados recientes')
      );
      var resGrid = el('div', 'matches-grid');

      for (var i = 0; i < deportes.resultados.length; i++) {
        var r = deportes.resultados[i];
        var card = el('article', 'match-card');
        var meta = el('p', 'match-meta');
        appendMetaLine(meta, [r.competicion, r.estado]);
        card.appendChild(meta);

        var teams = el('div', 'match-teams');
        var rowLocal = el('div', 'match-row');
        rowLocal.appendChild(
          el(
            'span',
            'match-team' + (r.ganador === 'local' ? ' is-winner' : ''),
            r.equipoLocal || ''
          )
        );
        rowLocal.appendChild(el('span', 'match-score', r.marcadorLocal || '—'));
        teams.appendChild(rowLocal);

        var rowVisit = el('div', 'match-row');
        rowVisit.appendChild(
          el(
            'span',
            'match-team' + (r.ganador === 'visitante' ? ' is-winner' : ''),
            r.equipoVisitante || ''
          )
        );
        rowVisit.appendChild(
          el('span', 'match-score', r.marcadorVisitante || '—')
        );
        teams.appendChild(rowVisit);

        card.appendChild(teams);
        if (r.nota) {
          card.appendChild(el('p', 'match-note', r.nota));
        }
        resGrid.appendChild(card);
      }
      resGroup.appendChild(resGrid);
      main.appendChild(resGroup);
    }

    if (Array.isArray(deportes.proximos) && deportes.proximos.length > 0) {
      var proxGroup = el('div', 'sports-group');
      proxGroup.appendChild(
        el('h3', 'sports-subsection-title', 'Próximos partidos')
      );
      var proxGrid = el('div', 'matches-grid');

      for (var j = 0; j < deportes.proximos.length; j++) {
        var pr = deportes.proximos[j];
        var pCard = el('article', 'match-card');
        var pMeta = el('p', 'match-meta');
        appendMetaLine(pMeta, [pr.competicion, pr.fechaHora]);
        pCard.appendChild(pMeta);
        pCard.appendChild(
          el(
            'p',
            'match-team',
            (pr.equipoLocal || '') + ' frente a ' + (pr.equipoVisitante || '')
          )
        );
        if (pr.nota) {
          pCard.appendChild(el('p', 'match-note', pr.nota));
        }
        proxGrid.appendChild(pCard);
      }
      proxGroup.appendChild(proxGrid);
      main.appendChild(proxGroup);
    }

    layout.appendChild(main);

    var sidebar = el('aside', 'page-sidebar');
    var fig = buildFigure(deportes.imagen);
    if (fig) {
      sidebar.appendChild(fig);
    }
    var video = buildVideoEmbed(deportes.video);
    if (video) {
      sidebar.appendChild(video);
    }
    var cronistaNote = buildEditorialNote(
      deportes.apunteCronista,
      'Apunte del cronista'
    );
    if (cronistaNote) {
      sidebar.appendChild(cronistaNote);
    }

    if (Array.isArray(deportes.fuentes) && deportes.fuentes.length > 0) {
      var sourcesCard = el('aside', 'sidebar-card');
      sourcesCard.appendChild(el('p', 'sidebar-card-label', 'Fuentes consultadas'));
      var sList = el('ul', 'sidebar-meta-list');
      for (var f = 0; f < deportes.fuentes.length; f++) {
        var src = deportes.fuentes[f];
        if (!src || !src.nombre) {
          continue;
        }
        var li = el('li', 'sidebar-meta-item');
        if (isSafeHttpUrl(src.url)) {
          li.appendChild(createExternalLink(src.nombre + ' ↗', src.url, 'source-link'));
        } else {
          li.textContent = src.nombre;
        }
        sList.appendChild(li);
      }
      sourcesCard.appendChild(sList);
      sidebar.appendChild(sourcesCard);
    }

    if (sidebar.childNodes.length > 0) {
      layout.appendChild(sidebar);
    } else {
      layout.classList.add('is-single');
    }

    page.appendChild(layout);
    page.appendChild(buildNextPager(edition, 'deportes'));

    return page;
  }

  function renderLimites(edition) {
    var limites = edition.limitesConocimiento;
    var page = el('div', 'edition-page limites-page page-enter');

    var header = el('div', 'section-header');
    var kicker = el('p', 'section-kicker');
    appendMetaLine(kicker, [
      limites.serie || 'Serie semanal',
      limites.entrega,
      getBylineText(limites)
    ]);
    header.appendChild(kicker);
    header.appendChild(el('h2', 'limites-topic', limites.titulo || 'Límites del Conocimiento'));
    if (limites.subtitulo) {
      header.appendChild(el('p', 'limites-subtitle', limites.subtitulo));
    }
    page.appendChild(header);

    var layout = el('div', 'page-layout');
    var main = el('article', 'page-main');

    if (limites.parrafos) {
      main.appendChild(
        buildParagraphs(limites.parrafos, 'prose-body prose-dropcap')
      );
    }

    if (limites.cita) {
      var quote = el('blockquote', 'limites-pullquote');
      quote.appendChild(el('p', '', limites.cita));
      main.appendChild(quote);
    }

    if (limites.preguntasAbiertas && limites.preguntasAbiertas.texto) {
      var closing = el('div', 'limites-closing');
      closing.appendChild(
        el(
          'h3',
          'limites-closing-title',
          limites.preguntasAbiertas.titulo || 'Preguntas abiertas'
        )
      );
      closing.appendChild(
        el('p', 'limites-closing-text', limites.preguntasAbiertas.texto)
      );
      main.appendChild(closing);
    }

    layout.appendChild(main);

    var sidebar = el('aside', 'page-sidebar');
    var fig = buildFigure(limites.imagen);
    if (fig) {
      sidebar.appendChild(fig);
    }
    var video = buildVideoEmbed(limites.video);
    if (video) {
      sidebar.appendChild(video);
    }

    if (Array.isArray(limites.puntos) && limites.puntos.length > 0) {
      var ptsCard = el('aside', 'sidebar-card');
      ptsCard.appendChild(el('p', 'sidebar-card-label', 'Claves del ensayo'));
      var list = el('ul', 'limites-points');
      for (var i = 0; i < limites.puntos.length; i++) {
        var pt = limites.puntos[i];
        if (!pt) {
          continue;
        }
        var li = el('li', 'limites-point');
        if (pt.titulo) {
          li.appendChild(el('strong', '', pt.titulo + ': '));
        }
        if (pt.descripcion) {
          li.appendChild(document.createTextNode(pt.descripcion));
        }
        list.appendChild(li);
      }
      ptsCard.appendChild(list);
      sidebar.appendChild(ptsCard);
    }

    var limNote = buildEditorialNote(limites.apunteEditorial, 'Apunte editorial');
    if (limNote) {
      sidebar.appendChild(limNote);
    }

    if (sidebar.childNodes.length > 0) {
      layout.appendChild(sidebar);
    } else {
      layout.classList.add('is-single');
    }

    page.appendChild(layout);
    page.appendChild(buildNextPager(edition, 'limites'));

    return page;
  }

  function renderNotaLigera(edition) {
    var nota = edition.notaLigera;
    var page = el('div', 'edition-page page-enter');

    var header = el('div', 'section-header');
    header.appendChild(
      el('p', 'section-kicker', nota.categoria || 'Columna cultural')
    );
    header.appendChild(el('h2', 'section-title', 'Nota Ligera'));
    page.appendChild(header);

    var layout = el('div', 'page-layout');
    var main = el('article', 'page-main');
    if (nota.titulo) {
      main.appendChild(el('h3', 'nota-ligera-title', nota.titulo));
    }
    var byline = getBylineText(nota);
    if (byline) {
      main.appendChild(el('p', 'nota-ligera-byline', byline));
    }
    if (nota.parrafos) {
      main.appendChild(buildParagraphs(nota.parrafos, 'prose-body prose-dropcap'));
    }
    layout.appendChild(main);

    var sidebar = el('aside', 'page-sidebar');
    var fig = buildFigure(nota.imagen);
    if (fig) {
      sidebar.appendChild(fig);
    }
    var video = buildVideoEmbed(nota.video);
    if (video) {
      sidebar.appendChild(video);
    }
    var noteBox = buildEditorialNote(nota.apunteEditorial, 'Dato al margen');
    if (noteBox) {
      sidebar.appendChild(noteBox);
    }
    if (sidebar.childNodes.length > 0) {
      layout.appendChild(sidebar);
    } else {
      layout.classList.add('is-single');
    }

    page.appendChild(layout);
    page.appendChild(buildNextPager(edition, 'nota-ligera'));

    return page;
  }

  function renderTrivia(edition) {
    var trivia = edition.trivia;
    var page = el('div', 'edition-page page-enter');

    var header = el('div', 'section-header');
    header.appendChild(el('p', 'section-kicker', 'Para cerrar'));
    header.appendChild(el('h2', 'section-title', 'Trivia'));
    page.appendChild(header);

    var layout = el('div', 'page-layout');
    var main = el('div', 'page-main');

    var card = el('div', 'trivia-card');
    card.appendChild(el('p', 'trivia-question', trivia.pregunta));

    var answerId = 'trivia-answer-panel';
    var button = el('button', 'trivia-button', 'Mostrar respuesta');
    button.type = 'button';
    button.setAttribute('aria-expanded', 'false');
    button.setAttribute('aria-controls', answerId);

    var answerPanel = el('div', 'trivia-answer');
    answerPanel.id = answerId;
    answerPanel.hidden = true;
    answerPanel.appendChild(el('p', 'trivia-answer-label', 'Respuesta'));
    answerPanel.appendChild(el('p', 'trivia-answer-text', trivia.respuesta));
    if (trivia.nota) {
      answerPanel.appendChild(el('p', 'trivia-answer-note', trivia.nota));
    }

    button.addEventListener('click', function () {
      var isOpen = button.getAttribute('aria-expanded') === 'true';
      button.setAttribute('aria-expanded', isOpen ? 'false' : 'true');
      button.textContent = isOpen ? 'Mostrar respuesta' : 'Ocultar respuesta';
      answerPanel.hidden = isOpen;
    });

    card.appendChild(button);
    card.appendChild(answerPanel);
    main.appendChild(card);
    layout.appendChild(main);

    var sidebar = el('aside', 'page-sidebar');
    var pages = buildPageSequence(edition);
    var totalRead = 0;
    for (var i = 0; i < pages.length; i++) {
      if (isRouteRead(edition.id, pages[i].key)) {
        totalRead++;
      }
    }
    var summary = el('div', 'sidebar-card');
    summary.appendChild(el('p', 'sidebar-card-label', 'Progreso de esta edición'));
    summary.appendChild(
      el(
        'h3',
        'sidebar-card-title',
        totalRead + ' de ' + pages.length + ' páginas visitadas'
      )
    );
    summary.appendChild(
      el(
        'p',
        'sidebar-weather-summary',
        'Puedes usar las flechas ← y → del teclado para pasar de página.'
      )
    );
    sidebar.appendChild(summary);
    layout.appendChild(sidebar);

    page.appendChild(layout);
    page.appendChild(buildNextPager(edition, 'trivia'));

    return page;
  }

  /* ------------------------------------------------------------------------
     Renderizado principal según la ruta activa
     ------------------------------------------------------------------------ */

  function renderCurrentRoute(shouldScrollTop) {
    if (!currentEdition) {
      return;
    }

    var route = parseRouteFromHash(window.location.hash, currentEdition);
    currentRoute = route;
    markRouteRead(currentEdition.id, route);
    updateNavHighlight(route);

    while (contentEl.firstChild) {
      contentEl.removeChild(contentEl.firstChild);
    }

    var view = null;
    if (route === 'portada') {
      view = renderPortada(currentEdition);
    } else if (route === 'clima') {
      view = renderClima(currentEdition);
    } else if (route === 'noticias') {
      view = renderNoticiasIndex(currentEdition);
    } else if (route.indexOf('articulo/') === 0) {
      var artIndex = parseInt(route.split('/')[1], 10);
      view = renderArticuloDetalle(currentEdition, artIndex);
    } else if (route === 'deportes') {
      view = renderDeportes(currentEdition);
    } else if (route === 'limites') {
      view = renderLimites(currentEdition);
    } else if (route === 'nota-ligera') {
      view = renderNotaLigera(currentEdition);
    } else if (route === 'trivia') {
      view = renderTrivia(currentEdition);
    } else {
      view = renderPortada(currentEdition);
    }

    if (view) {
      contentEl.appendChild(view);
    }

    if (shouldScrollTop) {
      window.scrollTo({ top: 0, behavior: 'auto' });
    }
  }

  function renderEdition(data, resetToCover, shouldScrollTop) {
    currentEdition = data && typeof data === 'object' ? data : FALLBACK_EDITION;

    if (editionTypeEl) {
      editionTypeEl.textContent = currentEdition.tipoEdicion || 'Edición';
    }
    if (editionDateEl) {
      editionDateEl.textContent = currentEdition.fecha || '';
    }

    if (resetToCover && window.location.hash !== '#portada') {
      ignoreNextHash = true;
      if (window.history && window.history.replaceState) {
        window.history.replaceState(null, '', '#portada');
      } else {
        window.location.hash = '#portada';
      }
      ignoreNextHash = false;
    }

    renderCurrentRoute(shouldScrollTop);
  }

  /* ------------------------------------------------------------------------
     Tema claro / oscuro persistente
     ------------------------------------------------------------------------ */

  function applyTheme(theme) {
    var normalized = theme === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', normalized);
    if (themeToggleEl) {
      themeToggleEl.setAttribute(
        'aria-pressed',
        normalized === 'dark' ? 'true' : 'false'
      );
    }
    if (themeLabelEl) {
      themeLabelEl.textContent = normalized === 'dark' ? 'Claro' : 'Oscuro';
    }
    try {
      localStorage.setItem(THEME_STORAGE_KEY, normalized);
      localStorage.removeItem(LEGACY_THEME_KEY);
    } catch (e) {
      /* Ignorar si el almacenamiento está restringido */
    }
  }

  function initTheme() {
    var current =
      document.documentElement.getAttribute('data-theme') === 'dark'
        ? 'dark'
        : 'light';
    applyTheme(current);

    if (themeToggleEl) {
      themeToggleEl.addEventListener('click', function () {
        var next =
          document.documentElement.getAttribute('data-theme') === 'dark'
            ? 'light'
            : 'dark';
        applyTheme(next);
      });
    }
  }

  /* ------------------------------------------------------------------------
     Carga de edición y hemeroteca (anti-caché)
     ------------------------------------------------------------------------ */

  function loadJson(url) {
    return fetch(withCacheBust(url), { cache: 'no-store' }).then(function (res) {
      if (!res.ok) {
        throw new Error('HTTP ' + res.status);
      }
      return res.json();
    });
  }

  function loadEdition(url, resetToCover) {
    contentEl.classList.add('is-loading');

    loadJson(url)
      .then(function (data) {
        renderEdition(data, resetToCover, resetToCover);
      })
      .catch(function () {
        renderEdition(FALLBACK_EDITION, resetToCover, resetToCover);
      })
      .finally(function () {
        contentEl.classList.remove('is-loading');
      });
  }

  function initArchive() {
    if (!archiveControlEl || !archiveSelectEl) {
      return;
    }

    loadJson(ARCHIVE_INDEX_URL)
      .then(function (entries) {
        if (!Array.isArray(entries) || entries.length === 0) {
          return;
        }

        while (archiveSelectEl.firstChild) {
          archiveSelectEl.removeChild(archiveSelectEl.firstChild);
        }

        var currentOpt = el('option', '', 'Edición actual');
        currentOpt.value = LATEST_URL;
        archiveSelectEl.appendChild(currentOpt);

        var addedCount = 0;
        for (var i = 0; i < entries.length; i++) {
          var item = entries[i];
          if (!item || !isSafeRelativeJsonUrl(item.archivo)) {
            continue;
          }
          if (item.archivo === LATEST_URL) {
            if (item.numeroEdicion) {
              currentOpt.textContent = 'Edición actual · ' + item.numeroEdicion;
            }
            continue;
          }
          var labelParts = [];
          if (item.fecha) {
            labelParts.push(item.fecha);
          }
          if (item.tipoEdicion) {
            labelParts.push(item.tipoEdicion);
          }
          if (item.numeroEdicion) {
            labelParts.push(item.numeroEdicion);
          }
          var opt = el(
            'option',
            '',
            labelParts.join(' · ') || item.titulo || item.id
          );
          opt.value = item.archivo;
          archiveSelectEl.appendChild(opt);
          addedCount++;
        }

        if (addedCount > 0) {
          archiveControlEl.hidden = false;
        }

        archiveSelectEl.addEventListener('change', function () {
          var targetUrl = archiveSelectEl.value;
          if (targetUrl === LATEST_URL || isSafeRelativeJsonUrl(targetUrl)) {
            loadEdition(targetUrl, true);
          }
        });
      })
      .catch(function () {
        archiveControlEl.hidden = true;
      });
  }

  /* ------------------------------------------------------------------------
     Eventos de navegación y teclado
     ------------------------------------------------------------------------ */

  window.addEventListener('hashchange', function () {
    if (ignoreNextHash) {
      return;
    }
    renderCurrentRoute(true);
  });

  document.addEventListener('keydown', function (ev) {
    if (ev.altKey || ev.ctrlKey || ev.metaKey || ev.shiftKey) {
      return;
    }
    var tag = ev.target && ev.target.tagName ? ev.target.tagName.toLowerCase() : '';
    if (
      tag === 'input' ||
      tag === 'textarea' ||
      tag === 'select' ||
      (ev.target && ev.target.isContentEditable)
    ) {
      return;
    }
    if (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') {
      if (!currentEdition) {
        return;
      }
      var pages = buildPageSequence(currentEdition);
      var idx = findPageIndex(pages, currentRoute);
      if (idx === -1) {
        return;
      }
      var target = ev.key === 'ArrowLeft' ? pages[idx - 1] : pages[idx + 1];
      if (target) {
        ev.preventDefault();
        navigateTo(target.hash);
      }
    }
  });

  initTheme();
  loadEdition(LATEST_URL, false);
  initArchive();
})();
