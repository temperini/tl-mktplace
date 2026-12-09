"""Rebuild the published JSON Schema contracts."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills/uapa/schemas"
T = {"type": "string", "minLength": 1, "pattern": r"\S"}
N = {"anyOf": [T, {"type": "null"}]}
V = {"type": "string", "pattern": r"^[0-9]+\.[0-9]+\.[0-9]+$"}
ID = {"type": "string", "pattern": r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$", "maxLength": 64}
HASH = {"type": "string", "pattern": r"^[0-9a-f]{64}$"}
OBJ = {"type": "object"}
INT = {"type": "integer", "minimum": 0}
BOOL = {"type": "boolean"}


def array(item=T, minimum=0):
    return {"type": "array", "items": item, "minItems": minimum}


def enum(*values):
    return {"enum": list(values)}


def obj(properties, optional=()):
    return {"type": "object", "additionalProperties": False,
            "properties": properties,
            "required": [key for key in properties if key not in optional]}


MODES = enum("CONTEXT-TO-PLUGIN", "IDEA-TO-PLUGIN", "HYBRID-TO-PLUGIN", "IMPROVE-PLUGIN",
             "PROCESS-TO-PLUGIN", "MIGRATE-PLUGIN", "DISCOVERY-FIRST")
PLATFORMS = enum("portable", "claude", "openai", "codex")
STATUS = enum("PROTOTIPO", "IMPLEMENTACAO_PARCIAL", "CANDIDATA_A_HOMOLOGACAO",
              "HOMOLOGADA_PELO_USUARIO", "VALIDADA_NO_AMBIENTE")
source = obj(dict(source_id=ID, title=T, reference=T, date=N, scope=T, access=T, sensitivity=T))
action = obj(dict(action_id=ID, name=T, description=T, source_ids=array(ID),
                  evidence_level=enum("CONFIRMADA", "INFERIDA", "PROPOSTA", "CONFLITANTE", "DESATUALIZADA", "INSUFICIENTE"),
                  effectiveness=enum("EFETIVA", "PARCIAL", "INEFETIVA", "NAO_TESTADA"),
                  inputs=array(), method=T, outputs=array(), dependencies=array(ID),
                  acceptance_criteria=array(T,1), risk=T, recommendation=T,
                  user_decision=enum("MANTER", "ALTERAR", "EXCLUIR", "ADICIONAR", "TORNAR_OPCIONAL",
                                     "TORNAR_CONDICIONAL", "MESCLAR", "DIVIDIR", "SUBSTITUIR", "INVESTIGAR")))
step = obj(dict(step_id=ID, action_id=ID, name=T, objective=T, preconditions=array(),
                required_inputs=array(), optional_inputs=array(), dependencies=array(ID),
                procedure=array(T,1), allowed_tools=array(), decision_rules=array(), expected_result=T,
                output_schema={"anyOf":[OBJ,{"type":"null"}]}, acceptance_criteria=array(T,1),
                postconditions=array(), exceptions=array(), fallback=T,
                retry_limit={"type":"integer","minimum":0,"maximum":5}, stop_conditions=array(),
                approvals=array(), evidence=array(),
                autonomy=enum("AUTOMATICA","AUTOMATICA_COM_VALIDACAO","CONDICIONAL","ASSISTIDA","MANUAL","SUJEITA_A_APROVACAO")))
approve = obj(dict(gate={"type":"integer","minimum":1,"maximum":4}, digest=HASH,
                   reference=T, approved_at=T))
catalog_entry = obj(dict(plugin_id=ID,name=T,slug=ID,description=T,version=V,routine_version=V,
                         platforms=array(PLATFORMS,1),skills=array(ID,1),dependencies=array(),
                         permissions=array(),artifact_paths=array(T,1),installation_status=T,test_status=T,
                         created_at=T,updated_at=T,last_research_at=N,available_updates=array(),status=STATUS))
model = obj(dict(vendor=enum("OpenAI","Anthropic"),model_name=T,official_model_id=N,status=T,
                 availability=T,capabilities=array(),limitations=array(),source_urls=array(T,1),checked_at=T,
                 family=N,version=N,released_at=N,products=array(),api=N,modalities=array(),tools=array(),
                 context_limit={"anyOf":[INT,{"type":"null"}]},output_limit={"anyOf":[INT,{"type":"null"}]},
                 reasoning=N,structured_outputs=N,agentic=N,cost=N,suitability=array()), 
            optional=("family","version","released_at","products","api","modalities","tools",
                      "context_limit","output_limit","reasoning","structured_outputs","agentic","cost","suitability"))
schemas = {
    "briefing": obj(dict(briefing_version=V,problem=T,primary_goal=T,secondary_goals=array(),user_profile=T,
                         inputs=array(),outputs=array(T,1),requirements=array(),preferences=array(),
                         restrictions=array(),autonomy=T,success_criteria=array(T,1),risks=array(),
                         assumptions=array(),unknowns=array(),scope=array(T,1),out_of_scope=array(),
                         source_inventory=array(source))),
    "action-register": array(action,1),
    "routine-baseline": obj(dict(routine_id=ID,version=V,objective=T,invariants=array(),parameters=OBJ,
                                  steps=array(step,1),dependencies=array(),decision_rules=array(),approval_points=array(),
                                  acceptance_criteria=array(T,1),failure_handling=T,permissions=array(),
                                  approved_at=N,approval_reference=N)),
    "architecture-baseline": obj(dict(architecture_id=ID,version=V,routine_version=V,
                                       platform_targets=array(PLATFORMS,1),components=array(T,1),skills=array(ID,1),
                                       integrations=array(),dependencies=array(),permissions=array(),
                                       distribution_strategy=T,update_policy=T,risks=array(),approval_reference=N,
                                       display_name=T,description=T)),
    "model-registry": array(model,1),
    "execution-report": obj(dict(execution_id=ID,plugin_id=ID,plugin_version=V,routine_version=V,
                                  environment=T,model=N,research_status=T,research_date=N,updates_identified=array(),
                                  updates_applied=array(),updates_pending_approval=array(),inputs_validated=BOOL,
                                  steps=array(OBJ),outputs=array(),evidence=array(),tests=array(OBJ),
                                  approvals=array(approve),warnings=array(),errors=array(),limitations=array(),status=T)),
    "plugin-registry": array(catalog_entry),
    "project-state": obj(dict(project_id=ID,project_name=T,creation_mode=MODES,current_state=T,
                               briefing_version=N,routine_version=N,architecture_version=N,
                               source_inventory=array(source),action_register=array(ID),decision_log=array(approve),
                               approvals=array(approve),research_status=T,artifact_paths=array(),test_status=T,
                               pending_issues=array(),next_allowed_state=T,created_at=T)),
    "research-log": obj(dict(status=enum("PESQUISA_VERIFICADA", "PESQUISA_PARCIAL", "PESQUISA_INDISPONIVEL"),
        checked_at=T, limitations=array(), sources=array(obj(dict(source_id=ID, title=T, url=T,
        author=T, category=T, published_at=N, checked_at=T, version=N, finding=T, limits=T,
        confidence=T, decision=T))))),
    "release": obj(dict(version=V,architecture_digest=HASH,artifacts=array(obj(dict(filename=T,platform=PLATFORMS,sha256=HASH,size=INT)),1),
                         tests=array(OBJ,1),status=STATUS)),
}
if __name__ == "__main__":
    for name, schema in schemas.items():
        schema = {"$schema":"https://json-schema.org/draft/2020-12/schema","title":name,**schema}
        (ROOT / f"{name}.json").write_text(json.dumps(schema, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
