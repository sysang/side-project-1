# Link Building

```mermaid

flowchart LR
  event-request>User request] -.-> obj-page(( Page ))  -- content ---->algo-processing ----> obj-display-page(( Display<br/>Page ))
  obj-ref-page(( Referee<br/>Pages)) -- associative --> obj-link(( Links )) -- phrase,link ----> algo-processing[[ PROCESSING<br/>replace phrases by links ]]

```

# Content Synthesizing

```mermaid

flowchart LR
 event-editor>Editor User] -.-> input-configuration[/Configuration/] ----> action-algorithm ----> obj-content(( Content ))
 obj-material[( Text<br/>Warehouse )] -- paragraphs ---> action-algorithm[[ +++<br/>ALGORITHM<br/>+++ ]]
 obj-document(( Imported<br/>Documents )) --> obj-material[( Text<br/>Warehouse )]
 obj-scrapedcontent(( Scraped<br/>Content )) --> obj-material[( Text<br/>Warehouse )]

```

# Content Synthesizing

```mermaid

flowchart LR
  o-editor>Editor User] -.-> a-creating-page[ CREATE PAGE<br/>ACTION ] --> o-dummy-page(( Dummy<br/>Page )) -- sections --> a-configure-page[ SYNTHESIZE CONTENT</br>for each section ]
  o-editor>Editor User] -.-> action-confiure[ CONFIGURE<br/>ACTION] -- configurations --> a-configure-page[[ SYNTHESIZE CONTENT<br/>for each section ]] --> o-text-page(( Text only<br/>Page ))
  o-text-page -- sections --> action-matching
  o-warehouse[( Image<br/>Collection )] -- images --> action-matching[[ Match<br/>Image to Text<br/>in each Section ]]
  action-matching --- o-page(( Final Page))


```
