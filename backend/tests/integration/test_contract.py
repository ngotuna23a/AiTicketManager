from fastapi.openapi.utils import get_openapi
from openapi_schema_validator import OAS30Validator
from openapi_spec_validator import validate

from app.main import CONTRACT
from app.schemas.tickets import CategoryCode, Priority, Status, TicketCreate, TicketPatch, TicketRead
import yaml


def expanded(schema, spec):
    if isinstance(schema,list):return [expanded(s,spec) for s in schema]
    if not isinstance(schema,dict):return schema
    if '$ref' in schema:
        value=spec
        for key in schema['$ref'][2:].split('/'):value=value[key]
        return expanded(value,spec)
    return {k:expanded(v,spec) for k,v in schema.items()}


def check(response, spec, path, method):
    definition=spec['paths'][path][method]['responses'][str(response.status_code)]
    if response.status_code==204:
        assert response.content==b'' and 'content' not in definition
    else:
        schema=expanded(definition['content']['application/json']['schema'],spec)
        OAS30Validator(schema,format_checker=OAS30Validator.FORMAT_CHECKER).validate(response.json())


def test_openapi_valid_and_swagger(client,app):
    spec=client.get('/openapi.json').json()
    assert spec['openapi']=='3.0.3' and spec['x-ai-mode']=='MOCK'
    validate(spec)
    assert spec==yaml.safe_load(CONTRACT.read_text(encoding='utf-8'))
    docs=client.get('/docs')
    assert docs.status_code==200 and '/openapi.json' in docs.text and 'SwaggerUIBundle' in docs.text


def test_route_and_schema_drift(client,app):
    spec=app.openapi()
    generated=get_openapi(title='runtime',version='0',routes=app.routes)
    assert set(generated['paths'])==set(spec['paths'])
    for path,methods in spec['paths'].items():
        assert set(methods)==set(generated['paths'][path])
        for method,operation in methods.items():
            runtime=generated['paths'][path][method]
            assert runtime['operationId']==operation['operationId']
            assert {p['name'] for p in runtime.get('parameters',[])}=={p['name'] for p in operation.get('parameters',[])}
            for parameter in operation.get('parameters',[]):
                if parameter['name']=='id':
                    actual=next(p for p in runtime['parameters'] if p['name']=='id')
                    assert actual['schema']['maximum']==parameter['schema']['maximum']==9223372036854775807
            success=next(c for c in operation['responses'] if c.startswith('2'))
            assert success in runtime['responses']
    schemas=spec['components']['schemas']
    for dto,name in [(TicketCreate,'TicketCreate'),(TicketPatch,'TicketPatch'),(TicketRead,'Ticket')]:
        assert set(dto.model_fields)==set(schemas[name]['properties'])
    for enum,name in [(Status,'Status'),(Priority,'Priority'),(CategoryCode,'CategoryCode')]:
        assert [s.value for s in enum]==schemas[name]['enum']
    for field,limit in [('title',120),('description',2000)]:
        assert TicketCreate.model_json_schema()['properties'][field]['maxLength']==schemas['TicketCreate']['properties'][field]['maxLength']==limit
    assert set(schemas['Ticket']['required'])==set(TicketRead.model_fields)
    create_validator=OAS30Validator(expanded(schemas['TicketCreate'],spec))
    create_validator.validate({'title':'Synthetic','description':'Text'})
    assert list(create_validator.iter_errors({'title':'\x00Synthetic','description':'Text'}))
    summary_validator=OAS30Validator(schemas['Ticket']['properties']['summary'])
    summary_validator.validate(None)
    summary_validator.validate('Synthetic summary')
    assert list(summary_validator.iter_errors('\x00Synthetic'))


def test_runtime_responses_match_contract(client,app):
    spec=app.openapi()
    response=client.post('/tickets',json={'title':'Demo invoice','description':'Synthetic payment question'})
    check(response,spec,'/tickets','post');id=response.json()['id']
    for method,url,path,kwargs in [
        ('get','/tickets','/tickets',{}),
        ('get',f'/tickets/{id}','/tickets/{id}',{}),
        ('patch',f'/tickets/{id}','/tickets/{id}',{'json':{'status':'IN_PROGRESS'}}),
        ('post',f'/tickets/{id}/classify','/tickets/{id}/classify',{}),
        ('get','/dashboard/stats','/dashboard/stats',{}),
        ('delete',f'/tickets/{id}','/tickets/{id}',{}),
        ('get',f'/tickets/{id}','/tickets/{id}',{}),
        ('post','/tickets','/tickets',{'json':{'title':'','description':'x'}}),
    ]:check(getattr(client,method)(url,**kwargs),spec,path,method)
