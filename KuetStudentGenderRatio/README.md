# KUET Student Gender Ratio

The notebook compares enrollment across 15 departments at Khulna University of Engineering and Technology (KUET) using the 27 October 2019 snapshot.

## Features

- Loads the local CSV by default
- Supports an optional HTTPS request to the original KUET student list
- Generates two types of bar chart visualizations:
  - **Department-wise breakdown** -- stacked bar chart showing the percentage of male and female students in each department
  - **University-wide distribution** -- bar chart showing how female students are distributed across departments
- Automatic labeling with percentage values and timestamps from the data source

## Sample Output

**Department-wise Gender Percentage**

![Percentage of Boys and Girls Department wise in KUET](images/Percentage%20of%20Boys%20&%20Girls%20Department%20wise%20in%20KUET%20(27%20October%202019).png)

**Female Student Distribution Across Departments**

![Girls in KUET](images/Girls%20in%20KUET%20(27%20October%202019).png)

## Tech Stack

- **Python 3**
- **requests** -- HTTP requests for web scraping
- **BeautifulSoup4** -- HTML parsing and data extraction
- **pandas** -- data manipulation and CSV handling
- **matplotlib** -- chart generation

## How to Run

1. From the repository root, activate your Python environment and install the pinned dependencies.

   ```bash
   python -m pip install --require-hashes -r requirements.txt
   cd KuetStudentGenderRatio
   ```

2. Open and run the Jupyter notebook:

   ```bash
   jupyter notebook "Kuet Student Gender Ratio.ipynb"
   ```

   Run the cells in order. To try a refresh, change the load cell to `df = data_extract(online=True)`. If the historical endpoint is unavailable or the table has changed, the notebook warns you and loads the bundled CSV. It leaves the original file intact.

## Project Structure

```
KuetStudentGenderRatio/
  Kuet Student Gender Ratio.ipynb   # Main notebook
  README.md
  data/
    Last Updated.csv                # Cached student data
  images/
    Girls in KUET (27 October 2019).png
    Percentage of Boys & Girls Department wise in KUET (27 October 2019).png
```

## Data Source

The snapshot originated from the [KUET official portal](https://www.kuet.ac.bd/).
