"""Dated food recalls, regulatory notices, current tariff text and border activity."""
from __future__ import annotations

from datetime import date
import pandas as pd
from import_utils import _ensure_utils_import
from produce_sources.common import get,publish

FDA='https://api.fda.gov/food/enforcement.json'
REGISTER='https://www.federalregister.gov/api/v1/documents.json'
BORDER='https://data.bts.gov/resource/keg4-3bc2.json'


def fetch_recalls():
    query='product_description:(avocado OR guacamole OR mango OR blueberry OR blueberries OR papaya OR tomato OR tomatoes)'
    output=[];skip=0
    while True:
        payload=get(FDA,params={'search':query,'limit':1000,'skip':skip}).json()
        batch=payload.get('results',[])
        for row in batch:
            output.append({'DATE':pd.to_datetime(row['recall_initiation_date'],format='%Y%m%d').strftime('%Y-%m-%d'),
                           'EVENT_ID':row['event_id'],'RECALL_NUMBER':row['recall_number'],
                           'COMPANY':row.get('recalling_firm'),'PRODUCT':row.get('product_description'),
                           'REASON':row.get('reason_for_recall'),'CLASSIFICATION':row.get('classification'),
                           'STATUS':row.get('status'),'DISTRIBUTION':row.get('distribution_pattern'),
                           'PUBLISHED_DATE':row.get('report_date'),'EVENT_COUNT':1,'SOURCE':FDA})
        if len(batch)<1000:
            break
        skip+=1000
        if skip>25000:
            raise RuntimeError('FDA recall pagination exceeds API limit; source window must be split')
    return pd.DataFrame(output)


def fetch_regulations():
    rows=[]
    for term in ('avocado','guacamole','mango','blueberry','papaya'):
        params={'conditions[term]':term,'per_page':100,'order':'newest','conditions[publication_date][gte]':'2020-01-01'}
        url=REGISTER
        while url:
            payload=get(url,params=params).json();params=None
            for item in payload.get('results',[]):
                rows.append({'DATE':item['publication_date'],'DOCUMENT_NUMBER':item['document_number'],
                             'TERM':term,'TITLE':item['title'],'TYPE':item.get('type'),
                             'ABSTRACT':item.get('abstract'),'URL':item['html_url'],
                             'EVENT_COUNT':1,'SOURCE':'Federal Register official notices'})
            url=payload.get('next_page_url')
    return pd.DataFrame(rows)


def fetch_tariffs():
    records=get('https://hts.usitc.gov/reststop/search',params={'keyword':'0804.40'}).json()
    rows=[]
    for r in records:
        if str(r.get('htsno','')).startswith('0804.40'):
            rows.append({'DATE':date.today().isoformat(),'HTS_CODE':r['htsno'],'DESCRIPTION':r.get('description'),
                         'GENERAL_RATE_TEXT':r.get('general'),'SPECIAL_RATE_TEXT':r.get('special'),
                         'OTHER_RATE_TEXT':r.get('other'),'ADDITIONAL_DUTIES_TEXT':str(r.get('additionalDuties') or ''),
                         'SNAPSHOT_COUNT':1,'SOURCE':'USITC HTS current search'})
    return pd.DataFrame(rows)


def fetch_border():
    payload=get(BORDER,params={'$where':"border='US-Mexico Border' AND measure='Trucks' AND date >= '2020-01-01T00:00:00'",'$limit':50000,'$order':'date,port_code'}).json()
    if len(payload)>=50000:
        raise RuntimeError('BTS border response saturated; refusing partial panel')
    return pd.DataFrame([{'DATE':r['date'][:10],'PORT':r['port_name'],'PORT_CODE':r['port_code'],
                          'MEASURE':r['measure'],'TRUCKS':r['value'],'SOURCE':'BTS border crossing entry counts'} for r in payload])


def run():
    recalls,notices,tariffs,border=fetch_recalls(),fetch_regulations(),fetch_tariffs(),fetch_border()
    return (
        publish(recalls,'GLOBAL_PRODUCE_RECALLS',keys=['DATE','RECALL_NUMBER'],numeric=['EVENT_COUNT'],source=FDA,note='Dated recall archive; absence of a new recall is not a stale market quote. Product descriptions require review for relevant exposure.'),
        publish(notices,'GLOBAL_PRODUCE_REGULATIONS',keys=['DATE','DOCUMENT_NUMBER','TERM'],numeric=['EVENT_COUNT'],source=REGISTER,note='Keyword-matched official notices, not automatically classified trade bans. Effective dates and applicability require reading the linked notice.'),
        publish(tariffs,'US_AVOCADO_TARIFF_SNAPSHOTS',keys=['DATE','HTS_CODE'],numeric=['SNAPSHOT_COUNT'],source='USITC HTS',note='Current tariff text snapshots. Base and preferential rates are not an all-in landed duty calculation; check origin eligibility and Chapter99 measures.'),
        publish(border,'US_MEXICO_BORDER_TRUCKS_MONTHLY',keys=['DATE','PORT_CODE','MEASURE'],numeric=['TRUCKS'],source='BTS',note='All inbound truck crossings, not avocado cargo or live border waiting times.')
    )

if __name__=='__main__':
    run()
