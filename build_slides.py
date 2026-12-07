"""Rebuild the six-page presentation PDF from the executed notebook and daily CSV."""
from pathlib import Path
import base64
import io
import json
import textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
NAVY, BLUE, GOLD, GRAY = '#123f51', '#176B87', '#E6A23C', '#526773'
SPEAKERS = [('Thomas Anquetin', 35), ('Florent Seydoux', 40), ('Casmir Rey', 55),
            ('Roy Wehbe', 65), ('Basile Chabrel', 55), ('Augustin Nilsson', 50)]


def page(number, title, subtitle):
    """Input: slide number, title and subtitle. Output: styled 16:9 figure."""
    fig = plt.figure(figsize=(16, 9), facecolor='#F5F8FA')
    fig.text(.055,.94,'CITI BIKE / NEW YORK / JAN-JUN 2025',color=BLUE,size=12,weight='bold')
    fig.text(.055,.86,title,color=NAVY,size=30,weight='bold')
    fig.text(.055,.805,subtitle,color=GRAY,size=15)
    speaker, seconds = SPEAKERS[number - 1]
    fig.text(.055,.035,f'ESILV | Programming for Data Science | {speaker} | {seconds} s',color=GRAY,size=10)
    fig.text(.93,.035,f'{number:02d} / 06',color=GRAY,size=10)
    return fig


def paragraph(fig, x, y, text, width=65, size=17, color=NAVY):
    """Input: figure, position, text and wrapping options. Output: a text artist."""
    return fig.text(x,y,textwrap.fill(text,width),va='top',size=size,color=color,linespacing=1.5)


def main():
    """Input: executed notebook and daily CSV beside this script. Output: six-slide PDF."""
    notebook=json.loads((BASE/'CitiBike_Projet.ipynb').read_text(encoding='utf-8'))
    images=[o['data']['image/png'] for c in notebook['cells'] for o in c.get('outputs',[])
            if 'image/png' in o.get('data',{})]
    if len(images)!=5:
        raise ValueError('Run the notebook first; expected five generated analytical figures.')
    spatial=plt.imread(io.BytesIO(base64.b64decode(images[-1])))
    daily=pd.read_csv(BASE/'data/daily_trips_2025_H1.csv',parse_dates=['date']).set_index('date').trip_count
    days=(daily.index-daily.index[0]).days.to_numpy()
    wd=daily.index.day_of_week.to_numpy()
    x=np.column_stack([np.ones(len(daily)),days]+[(wd==d).astype(int) for d in range(1,7)])
    prediction=x[151:]@np.linalg.lstsq(x[:151],daily.iloc[:151].to_numpy(),rcond=None)[0]
    last=dict(zip(daily.iloc[144:151].index.day_of_week,daily.iloc[144:151]))
    baseline=[last[d] for d in wd[151:]]
    figures=[]
    f=page(1,'Understanding trips. Testing forecasts.','A reproducible analysis of recorded Citi Bike activity')
    paragraph(f,.06,.69,'How do trips vary across user groups, time and station locations?',45,27)
    paragraph(f,.06,.43,'Can January-May activity predict daily trip counts in June?',48,23)
    f.text(.64,.65,'4 analyses',size=38,color=BLUE,weight='bold')
    paragraph(f,.64,.56,'Grouping / frequent patterns\nForecasting / spatial clustering',30,18)
    f.text(.64,.36,'1 offline dashboard',size=25,color=BLUE,weight='bold')
    paragraph(f,.06,.22,'Thomas Anquetin (leader) | Florent Seydoux | Casmir Rey | Roy Wehbe | Basile Chabrel | Augustin Nilsson',110,15)
    f.text(.06,.11,'github.com/Thomas6157/citibike-nyc-analysis',size=14,color=BLUE)
    figures.append(f)

    f=page(2,'From trip records to reliable indicators','Official Citi Bike files | one row represents one trip, not one person')
    for pos,value,label in [(.06,'2,124,268','clean January trips'),(.38,'13','original variables'),(.66,'181 days','January-June history')]:
        f.text(pos,.66,value,size=34,color=BLUE,weight='bold')
        f.text(pos,.60,label,size=16,color=GRAY)
    paragraph(f,.06,.49,'Temporal: start and end timestamps. Spatial: station IDs and coordinates. Analytical: membership, bike type and duration.',57,18)
    paragraph(f,.56,.49,'Check types, ranges, missing values and duplicates. Remove 207 December departures. Retain long positive trips; report mean and median.',47,18)
    paragraph(f,.06,.24,'January details feed three analyses. Six-month daily totals feed forecasting. Apply location exclusions only to the spatial query.',100,18)
    f.text(.06,.115,'Source: citibikenyc.com/system-data | Cleaning decisions and counts documented in the notebook',size=12,color=GRAY)
    figures.append(f)

    f=page(3,'Who rides, and which combinations recur?','Query 1: grouped duration statistics | Query 2: exact frequent-itemset enumeration')
    ax=f.add_axes([.08,.24,.40,.48],facecolor='white')
    xx=np.arange(2)
    ax.bar(xx-.16,[14.26,9.27],.32,label='Mean',color=BLUE)
    ax.bar(xx+.16,[9.04,6.86],.32,label='Median',color=GOLD)
    ax.set_xticks(xx,['Casual','Member']); ax.set_ylabel('Minutes'); ax.set_ylim(0,18)
    ax.legend(frameon=False); ax.spines[['top','right']].set_visible(False)
    for bars in ax.containers: ax.bar_label(bars,fmt='%.2f',padding=3)
    f.text(.56,.66,'49.61%',size=44,color=BLUE,weight='bold')
    paragraph(f,.56,.57,'Member + weekday + short trip (up to 10 minutes)',35,21)
    paragraph(f,.56,.39,'109 patterns at support >= 5%. Support = matching trips / eligible trips. Search combinations of up to three attributes.',40,17)
    paragraph(f,.08,.14,'Longer casual trips are descriptive, not causal. Frequent patterns can overlap; high support does not prove an unusual association.',105,15)
    figures.append(f)

    f=page(4,'Forecasting: outperforming a weekly baseline','Train January-May (151 days) | Test June (30 days) | No June targets used for training')
    ax=f.add_axes([.08,.28,.57,.45],facecolor='white')
    ax.plot(daily.index[151:],daily.iloc[151:]/1000,label='Observed',color='#252525')
    ax.plot(daily.index[151:],prediction/1000,label='Trend + weekday',color=BLUE)
    ax.plot(daily.index[151:],np.array(baseline)/1000,label='Weekly baseline',color=GOLD)
    ax.set_ylabel('Thousand trips / day'); ax.legend(fontsize=10,frameon=False)
    ax.tick_params(axis='x',rotation=20); ax.spines[['top','right']].set_visible(False)
    f.text(.70,.65,'18,472',size=33,color=BLUE,weight='bold')
    paragraph(f,.70,.58,'model MAE (trips/day)',25,16)
    f.text(.70,.45,'27,590',size=29,color=GRAY)
    paragraph(f,.70,.38,'baseline MAE (trips/day)',25,16)
    f.text(.70,.24,'33% lower MAE',size=21,color=BLUE,weight='bold')
    paragraph(f,.08,.13,'MAE is average absolute error. One test month; no weather or holiday inputs. The model forecasts recorded trips, not unmet demand.',110,15)
    figures.append(f)

    f=page(5,'Grouping nearby departure stations','Query 4: K-means on approximate local kilometre coordinates')
    ax=f.add_axes([.045,.10,.53,.65]); ax.imshow(spatial); ax.axis('off')
    f.text(.61,.67,'2,245 stations',size=30,color=BLUE,weight='bold')
    paragraph(f,.61,.57,'Five exploratory groups. Equal weight for each station. Silhouette score: 0.449.',34,20)
    paragraph(f,.61,.36,'565 trips excluded by spatial filters. These groups are not boroughs, and five is not a validated optimum.',36,17)
    paragraph(f,.61,.14,'Straight-line distances ignore rivers and bridges.',36,16)
    figures.append(f)

    f=page(6,'A complete pipeline, with clear limits','main() connects preparation, four analyses and the interactive HTML dashboard')
    paragraph(f,.06,.69,'Explore the dashboard',45,25,BLUE)
    paragraph(f,.06,.59,'Switch mean / median. Select pattern size and hover. Toggle forecast series. Filter station groups. Expand result tables.',48,20)
    paragraph(f,.57,.69,'What we can conclude',38,25,BLUE)
    paragraph(f,.57,.59,'Usage varies across membership and location. Trend and weekday effects improve on the weekly baseline for June.',41,20)
    paragraph(f,.06,.32,'Reproducible: executed notebook, source download scripts, daily aggregates, HTML results and public GitHub repository.',48,17)
    paragraph(f,.57,.32,'Limits: one detailed month, one test month, exploratory clusters. Next: weather data and rolling forecast evaluation.',44,17)
    f.text(.06,.11,'Next: live notebook and dashboard demonstration',size=20,color=BLUE,weight='bold')
    figures.append(f)

    with PdfPages(BASE/'Anquetin_slides.pdf') as pdf:
        pdf.infodict().update(Title='Citi Bike NYC - usage and forecasting',Author='Thomas Anquetin and team')
        for fig in figures: pdf.savefig(fig)
    # Optional review images stay beside the script, in an ignored directory.
    import os
    if os.environ.get('CITIBIKE_SLIDE_PREVIEWS') == '1':
        preview=BASE/'.slide_previews'
        preview.mkdir(exist_ok=True)
        for i,fig in enumerate(figures,1):
            fig.savefig(preview/f'slide_{i}.png',dpi=95)
    for fig in figures:
        plt.close(fig)
    print('Saved Anquetin_slides.pdf (6 pages)')


if __name__=='__main__':
    main()
