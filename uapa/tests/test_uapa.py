import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/uapa/scripts"
sys.path.insert(0, str(SCRIPTS))
import uapa
from package_tools import archive, read_json, unpack, validate_plugin

BRIEF = dict(briefing_version="1.0.0", problem="Revisões inconsistentes", primary_goal="Padronizar revisão",
             secondary_goals=[], user_profile="Equipe editorial", inputs=["Texto curto"], outputs=["Parecer"],
             requirements=["Citar a seção revisada"], preferences=[], restrictions=["Sem publicação"],
             autonomy="Assistida", success_criteria=["Parecer estruturado"], risks=[], assumptions=[],
             unknowns=[], scope=["Revisão editorial"], out_of_scope=["Publicação"], source_inventory=[])
ACTION = dict(action_id="revisar",name="Revisar",description="Ler e sugerir ajustes", source_ids=[],
              evidence_level="PROPOSTA",effectiveness="NAO_TESTADA",inputs=["Texto"],method="Comparação editorial",
              outputs=["Parecer"], dependencies=[],acceptance_criteria=["Citar trechos"],risk="Baixo",
              recommendation="Testar com fixture",user_decision="MANTER")
STEP = dict(step_id="parecer",action_id="revisar",name="Gerar parecer",objective="Revisão editorial",
            preconditions=[],required_inputs=["Texto"],optional_inputs=[],dependencies=[],
            procedure=["Identificar inconsistências", "Entregar parecer"],allowed_tools=[],decision_rules=[],
            expected_result="Parecer com ajustes",output_schema=None,acceptance_criteria=["Parecer cita trechos"],
            postconditions=[],exceptions=[],fallback="Pedir texto válido",retry_limit=1,
            stop_conditions=["Texto ausente"],approvals=[],evidence=[],autonomy="ASSISTIDA")
ROUTINE = dict(routine_id="editor",version="1.0.0",objective="Revisar textos",invariants=["Preserve intenção"],
               parameters={},steps=[STEP],dependencies=[],decision_rules=[],approval_points=[],
               acceptance_criteria=["Parecer acompanha revisão"],failure_handling="Solicitar texto legível",
               permissions=[],approved_at=None,approval_reference=None)
ARCHITECTURE = dict(architecture_id="editor",version="1.0.0",routine_version="1.0.0",
                    platform_targets=["portable","openai","claude","codex"],components=["Skill"],
                    skills=["editor"],integrations=[],dependencies=[],permissions=[],
                    distribution_strategy="ZIP privado",update_policy="Controle explícito",risks=[],
                    approval_reference=None,display_name="Editor",description="Use para revisar textos editoriais.")


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / "editor"
        uapa.initialize(self.project, "editor", "IDEA-TO-PLUGIN", "Editor")

    def propose(self, gate, *data):
        inputs=[]
        for n, item in enumerate(data):
            path=self.root / f"input-{gate}-{n}.json"
            uapa.write(path,item)
            inputs.append(path)
        return uapa.propose(self.project,gate,inputs)

    def synthetic_approval(self, gate):
        return uapa.approve(self.project,gate,f"FIXTURE - aprovação sintética {gate}",True)

    def ready(self):
        for gate, data in ((1,(BRIEF,[ACTION])),(2,(ROUTINE,)),(3,(ARCHITECTURE,))):
            self.propose(gate,*data)
            self.synthetic_approval(gate)

    def test_end_to_end_four_platforms(self):
        self.ready()
        report=uapa.generate(self.project)
        self.assertEqual(len(report["artifacts"]),4)
        self.assertEqual(uapa.project_status(self.project)["current_state"],"S19")
        with self.assertRaises(ValueError):
            uapa.release(self.project,self.root/"dist")
        self.synthetic_approval(4)
        out=self.root/"dist"
        uapa.release(self.project,out)
        self.assertEqual(uapa.project_status(self.project)["current_state"],"S20")
        for item in out.glob("*.zip"):
            static=validate_plugin(unpack(item))
            self.assertEqual(static["skills"],["editor"])
            for data in unpack(item).values():
                self.assertNotIn(b"FIXTURE -",data)

    def test_no_build_without_gates(self):
        with self.assertRaises(ValueError):
            uapa.generate(self.project)

    def test_order_and_explicit_approval(self):
        self.propose(1,BRIEF,[ACTION])
        with self.assertRaises(ValueError):
            uapa.approve(self.project,1,"arquivo externo",False)
        with self.assertRaises(ValueError):
            self.propose(2,ROUTINE)
        with self.assertRaises(ValueError):
            uapa.approve(self.project,1,"  ",True)

    def test_modified_proposal_invalidates_downstream(self):
        self.ready()
        uapa.generate(self.project)
        self.synthetic_approval(4)
        self.propose(1,{**BRIEF,"problem":"Mudança material"},[ACTION])
        state=uapa.project_status(self.project)
        self.assertEqual(state["approvals"],[])
        self.assertEqual(len(state["decision_log"]),4)
        with self.assertRaises(ValueError):
            uapa.release(self.project,self.root/"dist")

    def test_rejected_action_not_in_routine(self):
        self.propose(1,BRIEF,[{**ACTION,"user_decision":"EXCLUIR"}])
        self.synthetic_approval(1)
        with self.assertRaises(ValueError):
            self.propose(2,ROUTINE)

    def test_forward_dependency(self):
        self.propose(1,BRIEF,[ACTION])
        self.synthetic_approval(1)
        with self.assertRaises(ValueError):
            self.propose(2,{**ROUTINE,"steps":[{**STEP,"dependencies":["inexistente"]}]})

    def test_dependency_and_permission_scope(self):
        self.propose(1,BRIEF,[ACTION])
        self.synthetic_approval(1)
        self.propose(2,ROUTINE)
        self.synthetic_approval(2)
        with self.assertRaises(ValueError):
            self.propose(3,{**ARCHITECTURE,"dependencies":["servidor-externo"]})
        with self.assertRaises(ValueError):
            self.propose(3,{**ARCHITECTURE,"permissions":["enviar-email"]})

    def test_tool_not_in_routine_permissions(self):
        self.propose(1,BRIEF,[ACTION])
        self.synthetic_approval(1)
        self.propose(2,{**ROUTINE,"steps":[{**STEP,"allowed_tools":["e-mail"]}]})
        self.synthetic_approval(2)
        with self.assertRaisesRegex(ValueError,"ferramenta"):
            self.propose(3,ARCHITECTURE)

    def test_stale_candidate_cannot_be_approved(self):
        self.ready()
        report=uapa.generate(self.project)
        entry=report["artifacts"][0]
        (self.project/"candidates"/entry["sha256"]/entry["filename"]).write_bytes(b"corrompido")
        with self.assertRaises(ValueError):
            self.synthetic_approval(4)

    def test_known_secret_pattern_without_printing_value(self):
        private="sk-"+"proj-"+"x"*64
        with self.assertRaisesRegex(ValueError,"Possível segredo") as issue:
            self.propose(1,{**BRIEF,"problem":private},[ACTION])
        self.assertNotIn(private,str(issue.exception))

    def test_preserves_previous_candidate_and_regresses(self):
        self.ready()
        old=uapa.generate(self.project)
        new_same=uapa.generate(self.project)
        self.assertEqual(old,new_same)
        self.propose(3,{**ARCHITECTURE,"version":"1.0.1"})
        self.synthetic_approval(3)
        revised=uapa.generate(self.project)
        self.assertNotEqual(old["artifacts"][0]["sha256"],revised["artifacts"][0]["sha256"])
        for row in old["artifacts"]:
            self.assertTrue((self.project/"candidates"/row["sha256"]/row["filename"]).is_file())
        self.assertTrue(uapa.compare("1.0.1","1.0.0")["rollback"])

    def test_new_architecture_requires_new_candidate(self):
        self.ready()
        uapa.generate(self.project)
        self.synthetic_approval(4)
        self.propose(3,{**ARCHITECTURE,"version":"1.0.1"})
        self.synthetic_approval(3)
        with self.assertRaisesRegex(ValueError,"outra arquitetura"):
            self.synthetic_approval(4)

    def test_live_research_record_and_offline_fallback(self):
        log=self.root/"research.json"
        models=ROOT/"research/model-registry.json"
        baseline=uapa.load(ROOT/"research/RESEARCH_LOG.json")
        uapa.write(log,baseline)
        result=uapa.record_research(self.project,log,models)
        self.assertEqual(result["status"],"PESQUISA_VERIFICADA")
        self.assertGreater(len(result["added"]),50)
        previous=(self.project/"MODEL_REGISTRY.json").read_bytes()
        uapa.write(log,{**baseline,"status":"PESQUISA_INDISPONIVEL","sources":[]})
        result=uapa.record_research(self.project,log,None)
        self.assertTrue(result["previous_snapshot_preserved"])
        self.assertEqual(previous,(self.project/"MODEL_REGISTRY.json").read_bytes())

    def test_checkpoint_and_catalog_roundtrip(self):
        self.ready()
        uapa.generate(self.project)
        self.synthetic_approval(4)
        checkpoint=self.root/"checkpoint.zip"
        uapa.checkpoint(self.project,checkpoint)
        recovered=self.root/"restored"
        state=uapa.restore(checkpoint,recovered)
        self.assertEqual(len(state["approvals"]),4)
        path=self.root/"catalog.json"
        uapa.catalog("add",path,recovered)
        copy_path=self.root/"export.json"
        uapa.catalog("export",path,copy_path)
        self.assertEqual(uapa.catalog("import",self.root/"other.json",copy_path),uapa.load(path))

    def test_cli_error_and_no_partial_distribution(self):
        run=subprocess.run([sys.executable,str(SCRIPTS/"uapa.py"),"release",str(self.project),str(self.root/"dist")],
                           capture_output=True,text=True)
        self.assertEqual(run.returncode,2)
        self.assertFalse((self.root/"dist").exists())


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/"archive.zip"

    def test_zip_traversal(self):
        with ZipFile(self.path,"w") as content:
            content.writestr("../fuga.md","texto")
        with self.assertRaises(ValueError):
            unpack(self.path)

    def test_symlinks_are_rejected(self):
        info=ZipInfo("linked")
        info.create_system=3
        info.external_attr=0o120777 << 16
        with ZipFile(self.path,"w") as content:
            content.writestr(info,"target")
        with self.assertRaises(ValueError):
            unpack(self.path)

    def test_reject_case_conflict(self):
        archive(self.path,{"A.md":b"text","a.md":b"text"})
        with self.assertRaises(ValueError):
            unpack(self.path)

    def test_reject_invalid_zip_and_missing_manifest(self):
        self.path.write_bytes(b"not a zip")
        from zipfile import BadZipFile
        with self.assertRaises(BadZipFile):
            unpack(self.path)
        archive(self.path,{"README.md":b"content"})
        with self.assertRaises(ValueError):
            validate_plugin(unpack(self.path))

    def test_duplicate_json_is_invalid(self):
        with self.assertRaises(ValueError):
            read_json('{"key":1,"key":2}')

    def test_manifest_missing_skill(self):
        from package_tools import manifests
        with self.assertRaisesRegex(ValueError,"skill"):
            validate_plugin(manifests("test","Title","Test description","1.0.0","openai"))

    def test_schema_metaschema(self):
        if not importlib.util.find_spec("jsonschema"):
            self.skipTest("Teste do metaschema precisa da dependência de desenvolvimento jsonschema.")
        from jsonschema import Draft202012Validator
        for item in (ROOT/"skills/uapa/schemas").glob("*.json"):
            Draft202012Validator.check_schema(json.loads(item.read_text()))
        registry = json.loads((ROOT/"research/model-registry.json").read_text())
        Draft202012Validator(uapa.load(ROOT/"skills/uapa/schemas/model-registry.json")).validate(registry)


if __name__=="__main__":
    unittest.main()
