# Web Application Revisions (CoralDAC)

Revised text for the sections of `webapp-related-revisions.docx` (2026-11-14). Each section replaces the section with the same number. Text in [square brackets] is a note for the researchers.

---

##### 4.2.2.9 Final Setup: Model Ensemble and Filter Threshold

The final classification setup combines all trained models. Each patch is turned into eight versions, which are the four rotations by 90 degrees and their mirrored copies, and every version is passed through the three filter models and the three health classifiers. The class probabilities are averaged over the three seeds and the eight versions, separately for the filter and for the health classifier. If the averaged probability of OTHERS reaches the filter threshold, the patch is labelled OTHERS. Otherwise, it receives the health class with the highest averaged probability.

Before testing, the filter threshold was set on the 1,245 validation patches as the smallest value at which at least 95% of the coral patches are still kept as coral. This rule protects real coral colonies from being discarded by the filter, and it resulted in a threshold of 66.3%. Before the background of a patch is turned gray for the health classifier, the SAM 2.1 outline is cleaned by removing small detached pieces, filling small holes, and widening the outline slightly so that the edge of the colony keeps its color. The complete setup was then frozen and used both for the final test and for every photograph in the web application.

---

##### 4.2.2.10 Per-Image Class Count Aggregation

After classification, each quadrat photograph was treated as one sampling unit. The colonies that passed the filter were counted per health class, giving each image a four-column count vector of LC_count, PB_count, DC_count, and DCA_count. Patches labelled OTHERS were not counted. Every colony was stored with its box, outline, class, and confidence scores, so each count on the map can be traced back to the colonies drawn on its photograph.

---

##### 4.2.2.11 Cartographic Heatmap Generation

The CoralNet images carry one coordinate per station rather than one per image, so each image takes the latitude and longitude of its station. Coordinates were normalized by converting comma decimals to dots and removing degree symbols, and they were checked to lie between -90 and 90 for latitude and between -180 and 180 for longitude. The count vectors of the images in a station were summed, which sets the spatial resolution of the map at the station level. Coral Garden Deep and Coral Garden Shallow share one map point.

Because the stations have different numbers of photographs, the heatmap can show each value either as the mean number of colonies per photograph, called per quadrat, or as the station total. It shows one quantity at a time. By default, it shows Affected coral (%), the share of detected colonies that are partially bleached, dead, or dead with algae, on a fixed scale from 0 to 100%. Users can switch to the number of affected colonies or to the number of LC, PB, DC, or DCA colonies. Each station appears as a glow about 300 meters wide, and where two glows overlap, the higher value is shown instead of their sum so that nearby stations do not appear more affected than they are. The class mix of each station is shown separately in a donut chart.

---

##### 4.2.2.12 Web Application Integration

The results of the pipeline were integrated into a web application named CoralDAC, which presents coral health on an interactive map of the monitoring stations. All 1,796 CoralNet survey images were analyzed with the final pipeline, and the detected colonies, their health classes, and their confidence scores were stored in a cloud database that the application reads from.

The application lets users explore the results at three levels. The map shows the heatmap and the class mix of each station, a station page lists its images with their counts, and an image page shows the photograph with each detected colony outlined in the color of its health class. The classes shown in the application are model output and were not checked by an expert.

---

### 4.3 Analysis and Design

#### 4.3.1 Requirements Analysis

##### 4.3.1.1 Functional Requirements

Anyone can view the station map, the station pages, and the image pages without an account. Signed-in users can upload up to 200 JPEG or PNG images at a time and give their location through the GPS data of the photograph, by choosing one of the six monitoring stations, or by entering coordinates by hand. If the coordinates of an image lie within 1 kilometer of a station, the image is assigned to that station, and the location can also be added later. Once an analyzed upload has a station, it is counted on the map without review by a curator. Only the uploader can correct the class of a colony, change the station, or delete the upload. Every image record stores the uploader, the upload time, the source of the location, the model version, and the analysis time, so that each number on the map can be traced to its source.

##### 4.3.1.2 Non-Functional Requirements

For usability, the interface provides clear legends, short descriptions of each setting, image lists divided into pages, and thumbnails that load quickly. For accessibility, each health class keeps a fixed color, the controls can be used with a keyboard, and the layout supports light and dark themes and screens as narrow as 390 pixels. Station markers that would overlap on the map are drawn slightly apart for legibility and linked to their true position by a dashed line, while their stored coordinates stay unchanged. For security, only signed-in users can upload, users can change only their own photographs, and the original files, file names, and GPS data of uploads stay private.

#### 4.3.2 Activity Diagram

[IMAGE] Figure 8. Activity Diagram.

The workflow starts when a signed-in user uploads an image. The system refuses an image that is already part of the CoralNet survey, so that it is not counted twice. For any other image, the GPS data is read. If no valid GPS data is found, the user chooses a station, enters coordinates, or skips the location for now. The model server then runs the detector, the filter, SAM 2.1, and the health classifier, and the results appear in the user's uploads. If the image has a station, its counts are added to that station and the heatmap is refreshed. The uploader can later correct a class, change the station, or delete the image.

---

### 4.4 Development Model

[IMAGE] Figure 9. eXtreme Programming Development Model. Source: Wikimedia Commons

The study used Extreme Programming (XP) as its development model. Its short, feedback-driven cycles suited the gradual development of the models and the web application, since the results of each step guided the next.

Release Plan. The main milestones were the trained YOLOv8 detector, the trained ResNet50 filter and health classifier, the integrated pipeline, and the web application. These were scheduled around the adviser's evaluations and the thesis deadlines.

Iteration Plan. The work was divided into short iterations, each of which produced a concrete output such as a prepared dataset, a trained model, or a working page of the application.

Acceptance Test. Before testing, targets for the models were agreed with the thesis adviser, and each model was judged against them. Each page of the application was accepted once it displayed the output of the pipeline correctly.

Stand-Up Meeting. Short, regular meetings were held to track progress, set priorities, and resolve problems.

Pair Negotiation. Before starting a new feature, the researchers agreed on the approach and divided the tasks between them.

Unit Test. Automated checks were written for the data preparation, the cropping of colony patches, and the counting of colonies. The process notebooks also repeat each step of the methodology and compare the results with the original ones.

Code. Changes were committed regularly, and each update of the web application was built and tested on a preview site before it was published.

---

### 4.5 Development Approach

[IMAGE] Figure 10. Development Approach.

The study followed a bottom-up approach, in which the smallest components were built and checked first and then combined.

- Foundations and Utilities. The data folders, coordinate checks, image cropping, and records of every run were set up first.

- Data Preparation and Augmentation. The Roboflow and CoralNet images were cleaned and split into training, validation, and test sets, and the training sets were augmented.

- Object Detection (YOLOv8m). Three YOLOv8m detectors were trained and combined into one detector, whose confidence threshold was chosen on the CoralNet validation images.

- Patch Extraction and Expert Labeling. The detected colonies were cropped into patches and labelled as LC, PB, DC, DCA, or OTHERS.

- Classification (ResNet50 Filter and Health Classifier). The ResNet50 filter and health classifier were trained, with the health classifier using patches whose background was turned gray.

- Pipeline Integration and Testing. The detector, the filter, SAM 2.1, and the health classifier were combined into one pipeline with fixed thresholds. The pipeline was then frozen and tested on held-out images.

- Image-Level Aggregation. The classified colonies of each image were counted per health class.

- Heatmap Generation and Visualization. The counts were summed per station and shown as a heatmap, with a donut chart for the class mix of each station.

- Web Application Integration. The results of the pipeline on the survey images were loaded into a cloud database, and a model server was set up to analyze new uploads with the same pipeline.

---

### 4.6 Software Development Tools

The tools used for the machine-learning pipeline are listed in Table 3, and the tools used for the web application are listed in Table 4.

[Table 3 (two-stage pipeline) stays as it is.]

Table 4. Software Development Tools for the Web Application.

| Software/Framework | Version | Use |
|---|---|---|
| Next.js (React) | 16.3.5 (React 19.2.8) | Web application and its server routes |
| TypeScript | 5.9.3 | Programming language of the application |
| Tailwind CSS and shadcn/ui | 4.3.3 and 4.21.0 | Styling and user interface components |
| Leaflet and React Leaflet | 1.9.4 and 5.0.0 | Interactive web map |
| WebGL fragment shader | WebGL 1.0 (custom shader) | Heatmap rendering |
| Recharts | 3.8.0 | Donut charts and class charts |
| Esri basemaps | N/A | Street and satellite base maps |
| Supabase (PostgreSQL) | PostgreSQL 17.11 (supabase-js 2.119.0) | Database, user accounts, and access rules |
| Cloudflare R2 and Workers | N/A | Storage and delivery of the photographs |
| Modal | 1.6.4 (client) | GPU model server for uploaded photographs |
| Google Colab | N/A | GPU run of the pipeline on the survey images |
| Vercel | N/A | Hosting of the web application |
| Git and GitHub | 2.55.0 and N/A | Source control and collaboration |
| Visual Studio Code | 1.146.0 | Development environment |

---

### 4.8 Verification, Validation, and Testing

#### 4.8.4 Geospatial Processing Verification and Heatmap Verification

Coordinates were checked to satisfy −90 ≤ latitude ≤ 90 and −180 ≤ longitude ≤ 180, and the database rejects any value outside these ranges. For each image i, the count vector is c_i = [LC_i, PB_i, DC_i, DCA_i], and the total of a station is T_station = Σ c_i over the images of that station. These totals were compared with the totals shown in the application, and the number of images per station was compared with the survey records.

Moving overlapping markers apart for legibility did not change the stored coordinates or the station totals. The values shown on the heatmap matched the stored values for every quantity in the selector, and switching between quantities changed only what was displayed.

#### 4.8.5 Web Application Workflow

The workflow was tested on the deployed application. An account was created, and a photograph was uploaded without a location, assigned to a station, and then deleted. To check that survey images cannot be counted twice, an image that is already part of the CoralNet survey was uploaded, and the application refused it as intended. Every route was checked in the light and dark themes and at a screen width of 390 pixels. To confirm that the application shows the output of the pipeline unchanged, its results for a validation photograph were compared with a direct run of the pipeline on the same photograph, and both had the same 13 colonies with the same boxes and classes.

---

#### 5.1.2 Website Output Verification

The routes of the web application are listed in Table 22. The database held all 1,796 survey images, with 297 to 300 images per station as in the survey records, and 41,798 detections, each with an outline and a box that lies within the borders of its photograph. Eight randomly chosen photographs were opened through the service that delivers the photographs, and all of them loaded. The TypeScript compiler and ESLint reported no errors, and the production build succeeded.

Table 22. Routes of the web application.

| Route | Purpose |
|---|---|
| Station map | Heatmap and station markers, with a selector for the quantity shown |
| Station list | The six monitoring stations with their photographs and class mix |
| Station detail | The images, counts, and class distribution of a station |
| Image detail | Photograph with colony boxes and outlines, colony patches, and a table of detections |
| Upload | Upload for signed-in users, with the location from GPS data, a station, or coordinates |
| My uploads | The user's uploads, where a station can be set, a class corrected, or a photograph deleted |
| About | How the pipeline works, the health classes, and the limits of the application |

---

## APPENDIX D: SOFTWARE REQUIREMENTS SPECIFICATION

### 1. Introduction

#### 1.1 Purpose

CoralDAC presents the results of the two-stage pipeline, which uses YOLOv8 for colony detection and ResNet50 for health classification, on an interactive map of coral health by monitoring station. It also allows signed-in users to upload new images for analysis.

#### 1.2 Product Scope

The system covers a station map with a heatmap, station and image pages that show each colony with its box, outline, class, and confidence, and the upload of JPEG and PNG images with a location from GPS data, a station, or coordinates. Each upload is analyzed with the final pipeline on a GPU server, and its uploader can correct its classes, assign its station, or delete it.

### 2. Overall Description

#### 2.1 Product Perspective

The web application is the presentation layer of the study's workflow, which runs from the analysis of quadrat images to the mapping of coral health by station.

#### 2.2 Product Functions

- Display the station map, the heatmap, and the class mix of each station.
- Display each image with its detected colonies, classes, and confidence scores.
- Create user accounts with a username and a password.
- Upload images and give their location.
- Analyze each upload with the final pipeline and add it to the counts of its station.
- Allow the uploader to correct the classes of an upload, change its station, or delete it.

#### 2.3 User Classes and Characteristics

- Viewers, such as researchers, conservation practitioners, and the public, who explore the map and images without an account.
- Contributors, who sign in to upload images and manage their own uploads.

#### 2.4 Operating Environment

- The web application runs on Next.js 16, is hosted on Vercel, and uses Leaflet for the map.
- The data are stored in Supabase, which also manages the user accounts, and the photographs are stored in Cloudflare R2.
- The model server runs the pipeline on a GPU through Modal.
- Users need any modern web browser on a computer or a phone.

#### 2.5 Design and Implementation Constraints

- The spatial resolution is limited to the station, since the survey images carry one coordinate per station.
- Colonies are counted, but their area is not measured.
- Uploads are limited to JPEG and PNG images, with up to 200 images per batch.

#### 2.6 Assumptions and Dependencies

- Uploaded images are top-down photo-quadrat images similar to the CoralNet survey images.
- Each upload has GPS data, or its location is given by the uploader.
- The system depends on the availability of Vercel, Supabase, Cloudflare, and Modal.

### 3. External Interface Requirements

#### 3.1 User Interfaces

[Use the current screens from the Figma file "Coral Quadrat collage", page "CoralDAC web app UI".]

- Station Map [IMAGE]
- Station List [IMAGE]
- Station Detail [IMAGE]
- Image Detail [IMAGE]
- Image Detail with an enlarged colony [IMAGE]
- Upload [IMAGE]
- My Uploads [IMAGE]
- About [IMAGE]

#### 3.2 Hardware Interfaces

The application, database, storage, and model server all run on cloud services, so users need only a web browser.

#### 3.3 Software Interfaces

- The upload routes accept images from signed-in users, store the original file privately, and send it to the model server.
- The model server runs the pipeline and writes the colonies and display copies back to the database and storage.
- The application reads the station totals and image records from the database to build its pages.

#### 3.4 Communications Interfaces

All communication between the browser, the application, the database, the storage, and the model server uses HTTPS.

### 4. Functional Requirements

- FR-1 Viewing. The map, station pages, and image pages are open to everyone.
- FR-2 Accounts. Users sign up and sign in with a username and a password, and uploading requires signing in.
- FR-3 Upload. The system accepts JPEG and PNG images, up to 200 per batch, and refuses images that are already part of the CoralNet survey.
- FR-4 Location. The system uses the GPS data of the photograph, a chosen station, or range-checked coordinates. A location within 1 kilometer of a station is assigned to that station, and the location can be given later.
- FR-5 Analysis. Each upload is analyzed with the final pipeline on the model server.
- FR-6 Data Integration. An analyzed image with a station is added to the counts of that station and to the heatmap without review.
- FR-7 Ownership. Only the uploader can correct the classes of an upload, change its station, or delete it.
- FR-8 Provenance. Each image record stores the uploader, the upload time, the location source, the model version, and the analysis time.
- FR-9 Heatmap. The map shows one quantity at a time, per quadrat or as a station total, with a fixed color for each class.
- FR-10 Image Details. Each image page shows the boxes and outlines of the colonies, which can be turned on or off, together with their patches, classes, and confidence scores.

### 5. Non-Functional Requirements

- Usability. The interface provides clear legends, image lists divided into pages, and thumbnails that load quickly.
- Accessibility. Each class keeps a fixed color, the controls work with a keyboard, and light and dark themes are available.
- Security. Uploading requires signing in, users can change only their own images, and the original files and GPS data stay private.
- Cartographic Integrity. Moving markers apart for display never changes their stored coordinates.

---

## Notes for the researchers (not for the paper)

1. Uploads are written as working, as you decided (Modal payment pending). The station totals of 4.8.4 were checked on the live database on 2026-11-14 (all six stations equal).
2. 4.2.2.9 now says 66.3% (the earlier docx had 71.1%), and "Carthogenic" is corrected to "Cartographic".
3. The abstract, Chapter 1, and 6.1, 6.3, and 6.4 still describe the app as a prototype on demonstration data.
4. For the Appendix D screenshots, use the Figma captures. Screens 05 and 06 still need a visual check.
