-- Fix-ups for the tagged-PDF slide deck build (Makefile target `slides-pdf`).
-- Runs on pandoc's *beamer* writer output; the .tex is then compiled under
-- ltx-talk (see scripts/build_slides_pdf.py).
--
-- Pandoc's LaTeX writer drops fig-alt, so \includegraphics goes out with no
-- alt= key and the tagging code falls back to the filename. Rebuilding the
-- command here keeps the same descriptions the HTML slides use.
--
-- Also rewrites image paths: sources are under slides/img/, and the build
-- converts .svg to .pdf in a copy of that folder next to the .tex.

if not (FORMAT:match('latex') or FORMAT:match('beamer')) then return {} end

local function tex_escape(s)
  return (s:gsub('\\', '\\textbackslash{}'):gsub('([{}%%&#_%$])', '\\%1'))
end

-- Quarto widths are bare pixel counts on reveal's 1280px canvas, or a
-- percentage of the container. Pixels map to the same fraction of
-- \paperwidth, the one unit ltx-talk keeps stable inside columns; a
-- percentage maps to \linewidth.
local function to_length(v)
  local pct = v:match('^(%d+%.?%d*)%%$')
  if pct then return string.format('%.3f\\linewidth', tonumber(pct) / 100) end
  local n = v:match('^(%d+%.?%d*)$')
  if n then return string.format('%.3f\\paperwidth', tonumber(n) / 1280) end
  -- Anything else goes through as a TeX length. A stray % would start a
  -- comment and swallow the rest of the \includegraphics line.
  return (v:gsub('%%', ''))
end

local function build_path(src)
  return (src:gsub('%.svg$', '.pdf'))
end

-- The frame is 16:9 and only about 77mm of it is body, so the height cap is
-- what decides the width of a wide chart, not \linewidth. \figmaxht is set in
-- the preamble (scripts/build_slides_pdf.py); tune the deck there, once.
local function graphic(src, alt, width, height)
  local opts = {}
  if width  then opts[#opts+1] = 'width='  .. to_length(width)  end
  if height then opts[#opts+1] = 'height=' .. to_length(height) end
  if not width and not height then
    -- No size given: fill the column, but never past the frame.
    opts[#opts+1] = 'width=\\linewidth'
  end
  -- A width alone lets a tall image run off the bottom, so cap every figure
  -- that was not given an explicit height of its own.
  if not height then opts[#opts+1] = 'height=\\figmaxht' end
  opts[#opts+1] = 'keepaspectratio'
  opts[#opts+1] = 'alt={' .. tex_escape(alt) .. '}'
  return '\\includegraphics[' .. table.concat(opts, ',') .. ']{' .. build_path(src) .. '}'
end

function Image(el)
  local alt = el.attributes['fig-alt']
  if not alt or alt == '' then return nil end
  return pandoc.RawInline('latex',
    graphic(el.src, alt, el.attributes.width, el.attributes.height))
end

-- The decks put the course name above the lecture number with an HTML <br>,
-- which the LaTeX writer drops.
function RawInline(el)
  if el.format:match('html') and el.text:match('^<br%s*/?>$') then
    return pandoc.RawInline('latex', '\\\\')
  end
end

-- Attribution under a quotation ([Name]{.who}) goes on its own line, and
-- upright, since the quotation around it is italic.
function Span(el)
  -- [Title]{.book}: italic in the text colour, as on the web deck. A switch,
  -- not \textit, so the tagging code sees no argument-taking command.
  if el.classes:includes('book') then
    local inner = pandoc.List({pandoc.RawInline('latex', '{\\itshape ')})
    inner:extend(el.content)
    inner:insert(pandoc.RawInline('latex', '}'))
    return inner
  end
  if el.classes:includes('who') then
    local inner = pandoc.List({pandoc.RawInline('latex', '\\\\{\\small\\upshape ')})
    inner:extend(el.content)
    inner:insert(pandoc.RawInline('latex', '}'))
    return inner
  end
end

-- A paragraph that is only an image is centred.
function Para(el)
  if #el.content == 1 then
    local x = el.content[1]
    local tex
    if x.t == 'RawInline' and x.text:match('^\\includegraphics') then tex = x.text
    elseif x.t == 'Image' then local i = Image(x); tex = i and i.text end
    if tex then
      -- A group with \centering, not the center environment: center is a
      -- list, and its \topsep (plus \parskip on entry) pushed the image
      -- below the top of a column, off the level of the text beside it.
      return pandoc.RawBlock('latex', '{\\centering ' .. tex .. '\\par}')
    end
  end
end

-- Air between top-level list items, and a smaller share of it between
-- sub-points, matching the web deck. ltx-talk's own inter-item code overrides
-- the class-level knobs, so it is set from inside the first item, globally,
-- where it survives; a nested list therefore hands the parent's value back
-- when it ends.
local NESTED_SEP = '0.4\\listsep'
local function space_lists(blocks, depth)
  local i = 1
  while i <= #blocks do
    local b = blocks[i]
    if b.t == 'BulletList' or b.t == 'OrderedList' then
      for _, item in ipairs(b.content) do
        space_lists(item, depth + 1)
      end
      if #b.content > 0 then
        local own = depth == 0 and '\\listsep' or NESTED_SEP
        b.content[1]:insert(1, pandoc.RawBlock('latex', '\\global\\itemsep=' .. own))
        if depth > 0 then
          local parent = depth == 1 and '\\listsep' or NESTED_SEP
          blocks:insert(i + 1, pandoc.RawBlock('latex', '\\global\\itemsep=' .. parent))
          i = i + 1
        end
      end
    elseif b.t == 'Div' or b.t == 'BlockQuote' then
      space_lists(b.content, depth)
    end
    i = i + 1
  end
end
-- How much of the frame a figure may take depends on what else is on the
-- slide. A figure on its own can have nearly the whole body; one with a
-- caption or a line of instructions under it has to leave room, or the text
-- below runs off the bottom edge. \figmaxht is set per frame, so the
-- \setlength is local to that frame group and the preamble default stands
-- everywhere else.
local function slide_fig_height(blocks)
  local out, slide = pandoc.List(), pandoc.List()
  local function emit(g)
    local fig, other = false, false
    for _, b in ipairs(g) do
      if b.t == 'RawBlock' and b.text:match('\\includegraphics') then fig = true
      elseif b.t ~= 'Header' and b.t ~= 'RawBlock' then other = true end
    end
    if fig then
      local at = (#g > 0 and g[1].t == 'Header') and 2 or 1
      g:insert(at, pandoc.RawBlock('latex', '\\setlength{\\figmaxht}{'
        .. (other and '0.74' or '0.88') .. '\\textheight}'))
    end
    out:extend(g)
  end
  for _, b in ipairs(blocks) do
    if b.t == 'Header' and b.level == 2 then
      if #slide > 0 then emit(slide) end
      slide = pandoc.List({b})
    else
      slide:insert(b)
    end
  end
  if #slide > 0 then emit(slide) end
  return out
end

-- Columns under a lead sentence (::: plain, ::: eqgroup, or a bare paragraph): the paragraph
-- break, the columns row and the list's own top space stacked up to nearly two
-- blank lines, so the text looked detached from its lead (Div, lecture 22).
-- Pull the row up to about the gap between two bullets. Keep in step with
-- `.plain + .columns` in assets/slides.scss.
local function lead_above_columns(blocks)
  local out = pandoc.List()
  for _, b in ipairs(blocks) do
    local prev = out[#out]
    if b.t == 'Div' and b.classes:includes('columns') and prev
       and (prev.t == 'Para' or (prev.t == 'Div' and (prev.classes:includes('plain')
            or prev.classes:includes('eqgroup')))) then
      out:insert(pandoc.RawBlock('latex', '\\vspace{-1.1em}'))
    end
    out:insert(b)
  end
  return out
end

function Pandoc(doc)
  space_lists(doc.blocks, 0)
  doc.blocks = lead_above_columns(doc.blocks)
  doc.blocks = slide_fig_height(doc.blocks)
  return doc
end

-- Photo rows like the "About me" slide: `::: {.journey}` holding raw
-- <figure><img ...><figcaption>...</figcaption></figure> blocks, which pandoc
-- reads as paragraphs of inline HTML. Rebuilt as a row of images with the
-- captions on one line beneath, each image keeping its alt text.
local function journey(div)
  local pics, caps, in_cap, cap = {}, {}, false, {}
  -- <img> arrives as a RawInline and <figcaption> as a RawBlock, and walk()
  -- visits every inline before any block, so which caption a word belongs to
  -- is only knowable by reading the blocks in order.
  local function tag(text)
    local src, alt = text:match('<img%s+src="([^"]+)"%s+alt="([^"]*)"')
    -- Three photos side by side: each needs a width cap as well as a height
    -- one, or a landscape shot pushes the row past \linewidth and it wraps.
    if src then pics[#pics+1] = graphic(src, alt, '30%', '0.72\\textheight') end
    if text:match('<figcaption') then in_cap, cap = true, {} end
    if text:match('</figcaption') then
      in_cap = false; caps[#caps+1] = tex_escape(table.concat(cap, ''))
    end
  end
  for _, b in ipairs(div.content) do
    if b.t == 'RawBlock' and b.format:match('html') then
      tag(b.text)
    elseif b.t == 'Plain' or b.t == 'Para' then
      local words = {}
      for _, i in ipairs(b.content) do
        if i.t == 'RawInline' and i.format:match('html') then tag(i.text)
        else words[#words+1] = pandoc.utils.stringify(i) end
      end
      if in_cap and #words > 0 then cap[#cap+1] = table.concat(words, '') end
    end
  end
  if #pics == 0 then return nil end
  local out = '\\begin{center}' .. table.concat(pics, '\\hspace{1em}')
  if #caps > 0 then
    out = out .. '\\\\[0.4em]{\\footnotesize\\color{muted}'
      .. table.concat(caps, ' \\quad {\\color{accent}$\\rightarrow$} \\quad ') .. '}'
  end
  return pandoc.RawBlock('latex', out .. '\\end{center}')
end

-- ltx-talk's column environment runs \@parboxrestore, which sets \parskip to
-- zero, so paragraphs inside a column would otherwise run together with no
-- separation at all. The type size is left alone: it should match the slides
-- either side of it.
local function column(div)
  div.content:insert(1, pandoc.RawBlock('latex', '\\parskip=\\bodyparskip'))
  return div
end

-- Quarto reads `: {tbl-colwidths="[40,20,20,20]"}` under a pipe table as
-- column widths; plain pandoc, which this build runs, reads it as a caption
-- and printed "Table 1: {tbl-colwidths=...}" under the table. Drop the
-- caption, keeping the widths on the table for a .fixedtable div to use.
function Table(tbl)
  local text = pandoc.utils.stringify(tbl.caption.long)
  local spec = text:match('^{tbl%-colwidths=.-%[([%d,%s]+)%].-}$')
  if not spec then return nil end
  tbl.caption.long = pandoc.Blocks({})
  tbl.attr.attributes['colwidths'] = spec
  return tbl
end

-- ::: {.fixedtable}, as in assets/slides.scss: the table takes its column
-- widths at 95% of the line (the PDF type is larger relative to the frame
-- than on the web), so it keeps one size as its rows fill in.
local function fixedtable(div)
  -- A table of formulas ({.formulas}) gets taller rows, so fractions in a cell
  -- clear the rules. \arraystretch had no effect under ltx-talk; array's
  -- \extrarowheight does.
  local tall = div.classes:includes('formulas') or div.classes:includes('gridtable')
  local lift = div.classes:includes('formulas') and '0.9em' or '0.3em'
  local out = pandoc.List({})
  if tall then
    -- {.fullsize}: a short grid table keeps the body type size (Div, lecture 22).
    local size = (div.classes:includes('gridtable') and not div.classes:includes('fullsize')) and '\\small' or ''
    out:insert(pandoc.RawBlock('latex', '\\begingroup' .. size .. '\\setlength{\\extrarowheight}{' .. lift .. '}'))
  end
  local grid = div.classes:includes('gridtable')
  out:extend(div.content:walk({
    Table = function(tbl)
      local spec = tbl.attr.attributes['colwidths']
      if not spec then return nil end
      local i = 0
      for w in spec:gmatch('%d+') do
        i = i + 1
        if tbl.colspecs[i] then tbl.colspecs[i][2] = 0.95 * tonumber(w) / 100 end
      end
      -- {.grouptable}: a row whose only filled cell is the first is a heading
      -- for the rows under it (a policy, a case). Set it across the whole
      -- table with air above, and make the header row bold.
      if div.classes:includes('grouptable') then
        local n = #tbl.colspecs
        -- wrap-none: a long heading must stay on one source line for the match below
        local tex = pandoc.write(pandoc.Pandoc({tbl}), 'latex', pandoc.WriterOptions({wrap_text = 'wrap-none'}))
        tex = tex:gsub('(\\begin{minipage}%[b%]{\\linewidth}\\raggedright)\n', '%1\\bfseries\n')
        -- A rule closes each group, so the table reads as blocks: heading,
        -- its row, a line (Div, lecture 22). The first heading sits under the
        -- header's own rule and needs none.
        local seen = 0
        tex = tex:gsub('\n([^\n&]+) ' .. string.rep('& ', n - 1) .. '\\\\\n', function(cell)
          seen = seen + 1
          local rule = seen > 1 and '\\midrule\\noalign{}\n' or ''
          return '\n' .. rule .. '\\multicolumn{' .. n .. '}{@{}l@{}}{' .. cell .. '} \\\\\n'
        end)
        -- The LaTeX writer leaves the closing rule in the table's foot, which
        -- does not print here; set it after the last row instead.
        tex = tex:gsub('\\bottomrule\\noalign{}\n\\endlastfoot', '\\endlastfoot')
        tex = tex:gsub('\\end{longtable}', '\\bottomrule\\noalign{}\n\\end{longtable}')
        return pandoc.RawBlock('latex', tex)
      end
      if not grid then return tbl end
      -- {.gridtable}: rules between every row and column, as on the web
      -- deck. Write the table to LaTeX and swap booktabs rules for \\hline
      -- (booktabs leaves gaps where vertical rules cross), add a rule after
      -- each body row, and a | between the column specs.
      local tex = pandoc.write(pandoc.Pandoc({tbl}), 'latex')
      tex = tex:gsub('\\toprule%b()', '\\hline'):gsub('\\toprule', '\\hline')
      tex = tex:gsub('\\midrule%b()', '\\hline'):gsub('\\midrule', '\\hline')
      tex = tex:gsub('\\bottomrule%b()', ''):gsub('\\bottomrule', '')
      tex = tex:gsub('@{}\n', '|', 1):gsub('@{}}', '|}', 1)
      tex = tex:gsub('(\n)(  >{)', '%1|%2'):gsub('{|\n|', '{|\n', 1)
      local head, body = tex:match('^(.-\\endlastfoot)(.*)$')
      if body then tex = head .. body:gsub('\\\\\n', '\\\\ \\hline\n') end
      tex = tex:gsub('\\begin{minipage}%[b%]', '\\begin{minipage}[t]')
      -- Header row bold and first column in the accent, as on the web deck.
      tex = tex:gsub('(\\begin{minipage}%[t%]{\\linewidth}\\%a+)\n', '%1\\bfseries\n')
      -- {.inkhead}: the first column bold in ink, to match the header row,
      -- where rows and columns are the same kind of label (Div, lecture 23).
      local first = div.classes:includes('inkhead') and '\\leavevmode\\bfseries{}' or '\\leavevmode\\bfseries\\color{accent}'
      local h, b = tex:match('^(.-\\endlastfoot\n)(.*)$')
      if b then
        b = b:gsub('([^\n]-) &', function(cell)
          return '{' .. first .. cell .. '} &'
        end, 1)
        b = b:gsub('(\\hline\n)([^\n&]-) &', '%1{' .. first .. '%2} &')
        tex = h .. b
      end
      return pandoc.RawBlock('latex', tex)
    end
  }))
  if tall then out:insert(pandoc.RawBlock('latex', '\\endgroup')) end
  return out
end

-- The boxed takeaway on the web deck: set off with air above and below.
-- Kept as a plain paragraph on purpose; a box here is a paragraph inside a
-- paragraph, which the tagging code cannot represent.
function Div(el)
  if el.classes:includes('journey') then return journey(el) end
  -- An empty ::: {.gap} div, the counterpart of .gap in assets/slides.scss.
  if el.classes:includes('gap') then
    return pandoc.RawBlock('latex', '\\vspace{0.8em}')
  end
  -- ::: {.eqmid .eqbelow}, the counterpart of .eqbelow in assets/slides.scss:
  -- a display equation with extra space after it, before a plain line.
  if el.classes:includes('eqbelow') then
    local out = pandoc.List(el.content)
    out:insert(pandoc.RawBlock('latex', '\\vspace{0.6em}'))
    return out
  end
  -- ::: eqmid alone: the equation sits after a paragraph break, which adds
  -- a parskip on top of the display skip, so pull it up to even the gaps.
  if el.classes:includes('eqmid') then
    local out = pandoc.List({pandoc.RawBlock('latex', '\\vspace{-0.7em}')})
    out:extend(el.content)
    return out
  end
  -- ::: eqgroup, the counterpart of .eqgroup in assets/slides.scss: a
  -- sentence and its display equation held close, with space after.
  -- The equation is its own paragraph in the source, which LaTeX would set
  -- after a paragraph break; appending it to the sentence's paragraph keeps
  -- only the display skip between them.
  if el.classes:includes('eqgroup') then
    local out = pandoc.List()
    for _, b in ipairs(el.content) do
      local prev = out[#out]
      local lone_math = b.t == 'Para' and #b.content == 1
        and b.content[1].t == 'Math' and b.content[1].mathtype == 'DisplayMath'
      if lone_math and prev and prev.t == 'Para' then
        prev.content:insert(b.content[1])
      else
        out:insert(b)
      end
    end
    out:insert(pandoc.RawBlock('latex', '\\vspace{0.4em}'))
    return out
  end
  -- {.big}: enlarged text, as .big does on the web deck (1.3em there).
  if el.classes:includes('big') then
    local out = pandoc.List({pandoc.RawBlock('latex', '\\begingroup\\Large')})
    out:extend(el.content)
    out:insert(pandoc.RawBlock('latex', '\\par\\endgroup'))
    return out
  end
  -- Muted text keeps its size and position; only the source line under a
  -- figure is also small and centred, as on the web deck.
  if el.classes:includes('dim') then
    local out = pandoc.List({pandoc.RawBlock('latex', '\\begingroup\\color{muted}')})
    out:extend(el.content)
    out:insert(pandoc.RawBlock('latex', '\\par\\endgroup'))
    return out
  end
  if el.classes:includes('figcap') or el.classes:includes('source') then
    local out = pandoc.List({pandoc.RawBlock('latex',
      '\\vspace{0.3em}\\begingroup\\footnotesize\\color{muted}\\centering')})
    out:extend(el.content)
    out:insert(pandoc.RawBlock('latex', '\\par\\endgroup'))
    return out
  end
  -- .tighteq, the counterpart of .tighteq in assets/slides.scss: a display
  -- equation that closes a bullet joins the bullet's own paragraph, so
  -- LaTeX sets only the display skip above it, not a paragraph break too.
  if el.classes:includes('tighteq') then
    el = el:walk({
      BulletList = function(list)
        for i, item in ipairs(list.content) do
          local out = pandoc.List()
          for _, b in ipairs(item) do
            local prev = out[#out]
            local lone_math = b.t == 'Para' and #b.content == 1
              and b.content[1].t == 'Math'
              and b.content[1].mathtype == 'DisplayMath'
            if lone_math and prev and (prev.t == 'Para' or prev.t == 'Plain') then
              prev.content:insert(b.content[1])
            else
              out:insert(b)
            end
          end
          list.content[i] = out
        end
        return list
      end,
    })
  end
  if el.classes:includes('column') then return column(el) end
  if el.classes:includes('fixedtable') then return fixedtable(el) end
  if el.classes:includes('takeaway') then
    local out = pandoc.List({pandoc.RawBlock('latex', '\\vspace{0.6em}')})
    out:extend(el.content)
    out:insert(pandoc.RawBlock('latex', '\\vspace{0.3em}'))
    return out
  end
end

-- The web deck colours a term inside an equation with \color{#8f4100}, which
-- MathJax reads as a CSS colour; xcolor does not, so point it at accent, and
-- any other #RRGGBB at xcolor's HTML model.
-- A label under a brace set as \style{font-size:90%}{\text{...}} (or 80%;
-- MathJax has no \footnotesize) becomes \text{\small ...} (or \footnotesize).
function Math(el)
  local t = el.text
  t = t:gsub('\\color{#8f4100}', '\\color{accent}')
  t = t:gsub('\\color{#(%x%x%x%x%x%x)}', '\\color[HTML]{%1}')
  t = t:gsub('\\style{font%-size:%s*80%%}{\\text{([^}]*)}}', '\\text{\\footnotesize %1}')
  t = t:gsub('\\style{font%-size:%s*90%%}{\\text{([^}]*)}}', '\\text{\\small %1}')
  if t ~= el.text then
    el.text = t
    return el
  end
end

-- `## Title {.smaller}` shrinks the type on a dense slide, as on the web deck.
function Header(el)
  if el.level == 2 and el.classes:includes('smaller') then
    return { el, pandoc.RawBlock('latex', '\\small') }
  end
end
