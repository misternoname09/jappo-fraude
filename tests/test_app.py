from fastapi.testclient import TestClient

from app import creer_app


def creer_client():
    def faux_modele(operation):
        return {"probabilite_fraude": 0.2, "decision": "accepter"}

    app = creer_app(
        charger=lambda: (faux_modele, "test-1"),
        enregistrer=lambda evenement: None,
    )
    return TestClient(app)


def test_accueil_indique_la_version_du_modele():
    with creer_client() as client:
        reponse = client.get("/")

    assert reponse.status_code == 200
    assert reponse.json()["version_modele"] == "test-1"


def test_prediction_accepte_une_operation_valide():
    operation = {
        "date_heure": "2026-12-08 12:00:00",
        "type_operation": "envoi",
        "montant_fcfa": 1000,
        "solde_avant_fcfa": 10000,
        "anciennete_compte_jours": 200,
        "nb_operations_24h": 1,
        "nouveau_beneficiaire": 0,
        "nouvel_appareil": 0,
    }

    with creer_client() as client:
        reponse = client.post("/predire", json=operation)

    assert reponse.status_code == 200
    assert reponse.json()["decision"] == "accepter"


def test_prediction_refuse_un_montant_invalide():
    operation = {
        "date_heure": "2026-12-08 12:00:00",
        "type_operation": "envoi",
        "montant_fcfa": 0,
        "solde_avant_fcfa": 10000,
        "anciennete_compte_jours": 200,
        "nb_operations_24h": 1,
        "nouveau_beneficiaire": 0,
        "nouvel_appareil": 0,
    }

    with creer_client() as client:
        reponse = client.post("/predire", json=operation)

    assert reponse.status_code == 422