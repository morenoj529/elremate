/* El remate — Lógica editorial estática de periódico en línea (sin APIs externas) */

(function () {
  'use strict';

  var THEME_STORAGE_KEY = 'el-remate-tema';
  var LEGACY_THEME_KEY = 'patio-nueve-tema';
  var LATEST_URL = './data/latest.json';
  var ARCHIVE_INDEX_URL = './data/archivo/index.json';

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
        texto:
          'Por qué los archivos de texto plano siguen siendo la apuesta más duradera',
        seccion: '#noticias'
      }
    },
    enSeguimiento: [
      {
        nota: 'Serie semanal:',
        titulo:
          'Entrega 14 sobre la memoria humana y sus reconstrucciones cotidianas',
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

  var sectionObserver = null;
  var contentEl = document.getElementById('edition-content');
  var editionTypeEl = document.getElementById('edition-type');
  var editionDateEl = document.getElementById('edition-date');
  var archiveControlEl = document.getElementById('archive-control');
  var archiveSelectEl = document.getElementById('archive-select');
  var themeToggleEl = document.getElementById('theme-toggle');
  var themeLabelEl = document.getElementById('theme-toggle-label');

  /* ------------------------------------------------------------------------
     Utilidades seguras de DOM y URL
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
    if (typeof value !== 'string') {
      return false;
    }
    return /^https:\/\//i.test(value.trim());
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

  function isSafeSectionAnchor(value) {
    return typeof value === 'string' && /^#[a-zA-Z][a-zA-Z0-9_-]*$/.test(value.trim());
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

    if (item && isSafeSectionAnchor(item.seccion)) {
      anchor.href = item.seccion.trim();
      return anchor;
    }

    return null;
  }

  function buildFigure(imageData) {
    if (!imageData || !isSafeHttpsUrl(imageData.url)) {
      return null;
    }

    var figure = el('figure', 'editorial-figure');
    var img = document.createElement('img');
    img.className = 'editorial-figure-img';
    img.src = imageData.url.trim();
    img.alt = imageData.alt || imageData.pie || 'Fotografía de la edición';
    img.loading = 'lazy';
    img.decoding = 'async';
    img.setAttribute('referrerpolicy', 'no-referrer');
    img.setAttribute(
      'onerror',
      "var f=this.closest('figure');if(f){f.hidden=true;f.style.display='none';}"
    );
    img.addEventListener('error', function () {
      figure.hidden = true;
      figure.style.display = 'none';
    });

    figure.appendChild(img);

    if (imageData.pie || imageData.credito) {
      var caption = el('figcaption', 'editorial-figcaption');
      if (imageData.pie) {
        caption.appendChild(document.createTextNode(imageData.pie));
      }
      if (imageData.pie && imageData.credito) {
        var sep = el('span', 'meta-sep', '·');
        sep.setAttribute('aria-hidden', 'true');
        caption.appendChild(sep);
      }
      if (imageData.credito) {
        caption.appendChild(
          el('span', 'editorial-figcaption-credit', imageData.credito)
        );
      }
      figure.appendChild(caption);
    }

    return figure;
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

  function buildFollowUpBox(items) {
    if (!Array.isArray(items) || items.length === 0) {
      return null;
    }

    var maxItems = Math.min(items.length, 3);
    var box = el('aside', 'follow-up-box');
    box.setAttribute('aria-label', 'En seguimiento');
    box.appendChild(el('h3', 'follow-up-heading', 'En seguimiento'));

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

  function buildArticleBody(article, bodyClass) {
    var wrapper = el('div', bodyClass || 'prose-body');

    if (Array.isArray(article.secciones) && article.secciones.length > 0) {
      for (var i = 0; i < article.secciones.length; i++) {
        var sub = article.secciones[i];
        if (!sub) {
          continue;
        }
        if (sub.subtitulo) {
          wrapper.appendChild(el('h4', 'article-subheading', sub.subtitulo));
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

  /* ------------------------------------------------------------------------
     Renderizado de cada sección del periódico
     ------------------------------------------------------------------------ */

  function renderPortada(apertura, enSeguimiento) {
    if (!apertura) {
      return null;
    }
    var section = el('section', 'edition-section portada-section');
    section.id = 'portada';
    section.setAttribute('aria-labelledby', 'titulo-portada');

    var layout = el('div', 'portada-layout');
    var main = el('article', '');

    if (apertura.titulo) {
      var h2 = el('h2', 'portada-headline', apertura.titulo);
      h2.id = 'titulo-portada';
      main.appendChild(h2);
    }
    if (apertura.bajada) {
      main.appendChild(el('p', 'portada-deck', apertura.bajada));
    }

    var bylineParts = ['Portada'];
    if (apertura.numeroEdicion) {
      bylineParts.push(apertura.numeroEdicion);
    }
    var authorLine = getBylineText(apertura);
    if (authorLine) {
      bylineParts.push(authorLine);
    }
    var byline = el('p', 'portada-byline');
    appendMetaLine(byline, bylineParts);
    main.appendChild(byline);

    var fig = buildFigure(apertura.imagen);
    if (fig) {
      main.appendChild(fig);
    }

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

    var related = buildRelatedLink(apertura.relacionado);
    if (related) {
      main.appendChild(related);
    }

    var followUp = buildFollowUpBox(enSeguimiento);
    if (followUp) {
      main.appendChild(followUp);
    }

    layout.appendChild(main);
    section.appendChild(layout);
    return section;
  }

  function renderClima(clima) {
    if (!clima) {
      return null;
    }
    var section = el('section', 'edition-section');
    section.id = 'clima';
    section.setAttribute('aria-labelledby', 'titulo-clima');

    var header = el('div', 'section-header');
    var kickerParts = ['Pronóstico del día'];
    var weatherAuthor = getBylineText(clima);
    if (weatherAuthor) {
      kickerParts.push(weatherAuthor);
    }
    var kicker = el('p', 'section-kicker');
    appendMetaLine(kicker, kickerParts);
    header.appendChild(kicker);

    var title = el('h2', 'section-title', 'Clima');
    title.id = 'titulo-clima';
    header.appendChild(title);
    section.appendChild(header);

    var card = el('div', 'weather-card');

    var summaryBar = el('div', 'weather-summary-bar');
    var cityBlock = el('div', 'weather-city-block');
    cityBlock.appendChild(
      el('h3', 'weather-city', clima.ciudad || 'Los Mochis, Sinaloa')
    );
    if (clima.resumen) {
      cityBlock.appendChild(el('p', 'weather-overview', clima.resumen));
    }
    summaryBar.appendChild(cityBlock);

    if (clima.minima || clima.maxima) {
      var range = el('div', 'weather-range');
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
      summaryBar.appendChild(range);
    }

    card.appendChild(summaryBar);

    if (Array.isArray(clima.tramos) && clima.tramos.length > 0) {
      var grid = el('div', 'weather-grid');
      for (var i = 0; i < clima.tramos.length; i++) {
        var tramo = clima.tramos[i];
        var slot = el('article', 'weather-slot');
        slot.appendChild(el('h4', 'weather-slot-name', tramo.nombre || ''));
        if (tramo.horario) {
          slot.appendChild(el('p', 'weather-slot-time', tramo.horario));
        }
        slot.appendChild(
          el('p', 'weather-slot-temp', tramo.temperatura || '—')
        );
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

    var practicalNote =
      typeof clima.nota === 'string'
        ? clima.nota
        : clima.comentario && typeof clima.comentario.texto === 'string'
          ? clima.comentario.texto
          : '';
    if (practicalNote) {
      card.appendChild(el('p', 'weather-note', practicalNote));
    }

    section.appendChild(card);
    return section;
  }

  function renderNoticias(noticias) {
    if (
      !noticias ||
      !Array.isArray(noticias.articulos) ||
      noticias.articulos.length === 0
    ) {
      return null;
    }

    var section = el('section', 'edition-section');
    section.id = 'noticias';
    section.setAttribute('aria-labelledby', 'titulo-noticias');

    var header = el('div', 'section-header');
    header.appendChild(
      el('p', 'section-kicker', 'Tecnología, ciencia y sociedad')
    );
    var title = el(
      'h2',
      'section-title',
      noticias.titulo || 'Noticias y artículos'
    );
    title.id = 'titulo-noticias';
    header.appendChild(title);
    if (noticias.introduccion) {
      header.appendChild(el('p', 'section-intro', noticias.introduccion));
    }
    section.appendChild(header);

    var articulos = noticias.articulos;
    var leadIndex = -1;
    for (var i = 0; i < articulos.length; i++) {
      if (articulos[i] && articulos[i].destacado) {
        leadIndex = i;
        break;
      }
    }
    if (leadIndex === -1) {
      leadIndex = 0;
    }

    var lead = articulos[leadIndex];
    if (lead) {
      var leadEl = el('article', 'news-lead');
      var leadMeta = el('p', 'news-meta');
      appendMetaLine(leadMeta, [
        lead.categoria,
        lead.numeroEdicion,
        getBylineText(lead)
      ]);
      leadEl.appendChild(leadMeta);
      leadEl.appendChild(el('h3', 'news-lead-title', lead.titulo || ''));
      if (lead.resumen) {
        leadEl.appendChild(el('p', 'news-lead-summary', lead.resumen));
      }
      var leadFig = buildFigure(lead.imagen);
      if (leadFig) {
        leadEl.appendChild(leadFig);
      }
      var leadBody = buildArticleBody(lead, 'prose-body');
      if (leadBody) {
        leadEl.appendChild(leadBody);
      }
      if (lead.remate) {
        leadEl.appendChild(el('p', 'article-remate', lead.remate));
      }
      var leadNote = buildEditorialNote(lead.apunteEditorial, 'Opinión');
      if (leadNote) {
        leadEl.appendChild(leadNote);
      }
      if (lead.fuente) {
        leadEl.appendChild(el('p', 'news-source', 'Fuente: ' + lead.fuente));
      }
      var leadRelated = buildRelatedLink(lead.relacionado);
      if (leadRelated) {
        leadEl.appendChild(leadRelated);
      }
      section.appendChild(leadEl);
    }

    var rest = [];
    for (var j = 0; j < articulos.length; j++) {
      if (j !== leadIndex && articulos[j]) {
        rest.push(articulos[j]);
      }
    }

    if (rest.length > 0) {
      var grid = el('div', 'news-grid');
      for (var k = 0; k < rest.length; k++) {
        var art = rest[k];
        var item = el('article', 'news-item');
        var meta = el('p', 'news-meta');
        appendMetaLine(meta, [
          art.categoria,
          art.numeroEdicion,
          getBylineText(art)
        ]);
        item.appendChild(meta);
        item.appendChild(el('h3', 'news-item-title', art.titulo || ''));

        var artFig = buildFigure(art.imagen);
        if (artFig) {
          item.appendChild(artFig);
        }
        if (art.resumen) {
          item.appendChild(el('p', 'news-item-body', art.resumen));
        }

        var artBody = buildArticleBody(art, 'prose-body');
        if (artBody) {
          item.appendChild(artBody);
        }
        if (art.remate) {
          item.appendChild(el('p', 'article-remate', art.remate));
        }
        var artNote = buildEditorialNote(art.apunteEditorial, 'Opinión');
        if (artNote) {
          item.appendChild(artNote);
        }
        if (art.fuente) {
          item.appendChild(el('p', 'news-source', 'Fuente: ' + art.fuente));
        }
        var artRelated = buildRelatedLink(art.relacionado);
        if (artRelated) {
          item.appendChild(artRelated);
        }

        grid.appendChild(item);
      }
      section.appendChild(grid);
    }

    return section;
  }

  function renderDeportes(deportes) {
    if (!deportes) {
      return null;
    }

    var section = el('section', 'edition-section');
    section.id = 'deportes';
    section.setAttribute('aria-labelledby', 'titulo-deportes');

    var header = el('div', 'section-header');
    var sportsByline = getBylineText(deportes);
    header.appendChild(
      el('p', 'section-kicker', sportsByline || 'Crónica y resultados')
    );
    var title = el('h2', 'section-title', deportes.titulo || 'Deportes');
    title.id = 'titulo-deportes';
    header.appendChild(title);
    section.appendChild(header);

    if (deportes.cronica && (deportes.cronica.titulo || deportes.cronica.parrafos)) {
      var chronicle = el('article', 'sports-chronicle');
      if (deportes.cronica.titulo) {
        chronicle.appendChild(
          el('h3', 'sports-chronicle-title', deportes.cronica.titulo)
        );
      }
      var chronicleByline = getBylineText(deportes.cronica);
      if (chronicleByline) {
        chronicle.appendChild(el('p', 'news-meta', chronicleByline));
      }
      if (deportes.cronica.parrafos) {
        chronicle.appendChild(
          buildParagraphs(deportes.cronica.parrafos, 'prose-body')
        );
      }
      section.appendChild(chronicle);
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
      section.appendChild(resGroup);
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

        var pTeams = el('div', 'match-teams');
        var pMatch = el(
          'p',
          'match-team',
          (pr.equipoLocal || '') + ' frente a ' + (pr.equipoVisitante || '')
        );
        pMatch.style.margin = '0';
        pTeams.appendChild(pMatch);
        pCard.appendChild(pTeams);

        if (pr.nota) {
          pCard.appendChild(el('p', 'match-note', pr.nota));
        }
        proxGrid.appendChild(pCard);
      }

      proxGroup.appendChild(proxGrid);
      section.appendChild(proxGroup);
    }

    var cronistaNote = buildEditorialNote(
      deportes.apunteCronista,
      'Apunte del cronista'
    );
    if (cronistaNote) {
      section.appendChild(cronistaNote);
    }

    var sportsRelated = buildRelatedLink(deportes.relacionado);
    if (sportsRelated) {
      section.appendChild(sportsRelated);
    }

    return section;
  }

  function renderLimites(limites) {
    if (!limites) {
      return null;
    }

    var section = el('section', 'limites-section');
    section.id = 'limites';
    section.setAttribute('aria-labelledby', 'titulo-limites');

    var inner = el('div', 'limites-inner');

    var header = el('div', 'section-header');
    var kicker = el('p', 'section-kicker');
    appendMetaLine(kicker, [
      limites.serie || 'Serie semanal',
      limites.entrega,
      getBylineText(limites)
    ]);
    header.appendChild(kicker);

    var title = el('h2', 'section-title', 'Límites del Conocimiento');
    title.id = 'titulo-limites';
    header.appendChild(title);
    inner.appendChild(header);

    if (limites.titulo) {
      inner.appendChild(el('h3', 'limites-topic', limites.titulo));
    }
    if (limites.subtitulo) {
      inner.appendChild(el('p', 'limites-subtitle', limites.subtitulo));
    }

    var fig = buildFigure(limites.imagen);
    if (fig) {
      inner.appendChild(fig);
    }

    if (limites.parrafos) {
      inner.appendChild(
        buildParagraphs(limites.parrafos, 'prose-body prose-dropcap')
      );
    }

    if (limites.cita) {
      var quote = el('blockquote', 'limites-pullquote');
      quote.appendChild(el('p', '', limites.cita));
      inner.appendChild(quote);
    }

    if (Array.isArray(limites.puntos) && limites.puntos.length > 0) {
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
      inner.appendChild(list);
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
      inner.appendChild(closing);
    }

    var limNote = buildEditorialNote(
      limites.apunteEditorial,
      'Apunte editorial'
    );
    if (limNote) {
      inner.appendChild(limNote);
    }

    var limRelated = buildRelatedLink(limites.relacionado);
    if (limRelated) {
      inner.appendChild(limRelated);
    }

    section.appendChild(inner);
    return section;
  }

  function renderNotaLigera(nota) {
    if (!nota) {
      return null;
    }

    var section = el('section', 'edition-section');
    section.id = 'nota-ligera';
    section.setAttribute('aria-labelledby', 'titulo-nota-ligera');

    var header = el('div', 'section-header');
    header.appendChild(
      el('p', 'section-kicker', nota.categoria || 'Columna cultural')
    );
    var title = el('h2', 'section-title', 'Nota Ligera');
    title.id = 'titulo-nota-ligera';
    header.appendChild(title);
    section.appendChild(header);

    var article = el('article', 'nota-ligera-card');
    if (nota.titulo) {
      article.appendChild(el('h3', 'nota-ligera-title', nota.titulo));
    }
    var byline = getBylineText(nota);
    if (byline) {
      article.appendChild(el('p', 'nota-ligera-byline', byline));
    }
    var fig = buildFigure(nota.imagen);
    if (fig) {
      article.appendChild(fig);
    }
    if (nota.parrafos) {
      article.appendChild(buildParagraphs(nota.parrafos, 'prose-body'));
    }

    var noteBox = buildEditorialNote(nota.apunteEditorial, 'Dato al margen');
    if (noteBox) {
      article.appendChild(noteBox);
    }

    var rel = buildRelatedLink(nota.relacionado);
    if (rel) {
      article.appendChild(rel);
    }

    section.appendChild(article);
    return section;
  }

  function renderTrivia(trivia) {
    if (!trivia || !trivia.pregunta || !trivia.respuesta) {
      return null;
    }

    var section = el('section', 'edition-section');
    section.id = 'trivia';
    section.setAttribute('aria-labelledby', 'titulo-trivia');

    var header = el('div', 'section-header');
    header.appendChild(el('p', 'section-kicker', 'Para cerrar'));
    var title = el('h2', 'section-title', 'Trivia');
    title.id = 'titulo-trivia';
    header.appendChild(title);
    section.appendChild(header);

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
      if (isOpen) {
        button.setAttribute('aria-expanded', 'false');
        button.textContent = 'Mostrar respuesta';
        answerPanel.hidden = true;
      } else {
        button.setAttribute('aria-expanded', 'true');
        button.textContent = 'Ocultar respuesta';
        answerPanel.hidden = false;
      }
    });

    card.appendChild(button);
    card.appendChild(answerPanel);
    section.appendChild(card);

    return section;
  }

  function renderEdition(data) {
    var edition = data && typeof data === 'object' ? data : FALLBACK_EDITION;

    if (editionTypeEl) {
      editionTypeEl.textContent = edition.tipoEdicion || 'Dominical';
    }
    if (editionDateEl) {
      editionDateEl.textContent = edition.fecha || '';
    }

    while (contentEl.firstChild) {
      contentEl.removeChild(contentEl.firstChild);
    }

    var sections = [
      renderPortada(edition.apertura, edition.enSeguimiento),
      renderClima(edition.clima),
      renderNoticias(edition.noticias),
      renderDeportes(edition.deportes),
      renderLimites(edition.limitesConocimiento),
      renderNotaLigera(edition.notaLigera),
      renderTrivia(edition.trivia)
    ];

    for (var i = 0; i < sections.length; i++) {
      if (sections[i]) {
        contentEl.appendChild(sections[i]);
      }
    }

    setupSectionObserver();
  }

  /* ------------------------------------------------------------------------
     Observador de sección activa en la navegación
     ------------------------------------------------------------------------ */

  function setupSectionObserver() {
    if (sectionObserver) {
      sectionObserver.disconnect();
      sectionObserver = null;
    }

    var links = document.querySelectorAll('.nav-link');
    var linkMap = {};
    for (var i = 0; i < links.length; i++) {
      var key = links[i].getAttribute('data-section');
      if (key) {
        linkMap[key] = links[i];
      }
    }

    function setActive(sectionId) {
      for (var k in linkMap) {
        if (Object.prototype.hasOwnProperty.call(linkMap, k)) {
          linkMap[k].classList.toggle('is-active', k === sectionId);
        }
      }
    }

    setActive('portada');

    if (typeof window.IntersectionObserver !== 'function') {
      return;
    }

    var targets = contentEl.querySelectorAll('section[id]');
    if (!targets.length) {
      return;
    }

    sectionObserver = new IntersectionObserver(
      function (entries) {
        for (var j = 0; j < entries.length; j++) {
          if (entries[j].isIntersecting) {
            setActive(entries[j].target.id);
          }
        }
      },
      {
        rootMargin: '-28% 0px -62% 0px',
        threshold: 0
      }
    );

    for (var m = 0; m < targets.length; m++) {
      sectionObserver.observe(targets[m]);
    }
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

  function loadEdition(url, shouldScrollTop) {
    contentEl.classList.add('is-loading');

    loadJson(url)
      .then(function (data) {
        renderEdition(data);
      })
      .catch(function () {
        renderEdition(FALLBACK_EDITION);
      })
      .finally(function () {
        contentEl.classList.remove('is-loading');
        if (shouldScrollTop) {
          window.scrollTo({ top: 0, behavior: 'smooth' });
        }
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
     Inicio
     ------------------------------------------------------------------------ */

  initTheme();
  loadEdition(LATEST_URL, false);
  initArchive();
})();
