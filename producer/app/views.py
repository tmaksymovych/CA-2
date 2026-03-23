from flask import Blueprint, request, jsonify
from .models import db, Visitor, OutboxMessage, SkiPass

api_blueprint = Blueprint('api', __name__)

@api_blueprint.route("/visitors", methods=["POST"])
def create_visitor():
    data = request.get_json()
    new_visitor = Visitor()
    new_visitor.name = data.get("name")
    new_visitor.email = data.get("email")
    try:
        db.session.add(new_visitor)
        
        outbox_message = OutboxMessage()
        outbox_message.event_type = "visitor_created"
        outbox_message.payload = {
            "name": new_visitor.name,
            "email": new_visitor.email
        }
        outbox_message.processed = False
    
        db.session.add(outbox_message)
        db.session.commit()
        
        return jsonify({
            "id": new_visitor.id,
            "name": new_visitor.name,
            "email": new_visitor.email,
            "registration_date": new_visitor.registration_date.isoformat()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400
    
@api_blueprint.route("/visitors", methods=["GET"])
def get_visitors():
    visitors = Visitor.query.all()
    return jsonify([{
        "id": v.id,
        "name": v.name,
        "email": v.email,
        "registration_date": v.registration_date.isoformat()
    } for v in visitors]), 200

@api_blueprint.route("/visitors/<int:visitor_id>", methods=["GET"])
def get_visitor(visitor_id):
    visitor = Visitor.query.get(visitor_id)
    if visitor is None:
        return jsonify({"error": "Visitor not found"}), 404
    return jsonify({
        "id": visitor.id,
        "name": visitor.name,
        "email": visitor.email,
        "registration_date": visitor.registration_date.isoformat()
    }), 200

@api_blueprint.route('/visitors/<int:visitor_id>/ski-passes', methods=['POST'])
def purchase_ski_pass(visitor_id):
    data = request.get_json()
    visitor = Visitor.query.get(visitor_id)
    if visitor is None:
        return jsonify({"error": "Visitor not found"}), 404
    
    new_ski_pass = SkiPass()
    new_ski_pass.visitor_id = visitor_id
    new_ski_pass.type = data.get("type")
    new_ski_pass.valid_from = data.get("valid_from")
    new_ski_pass.valid_to = data.get("valid_to")

    try:
        db.session.add(new_ski_pass)

        outbox_message = OutboxMessage()
        outbox_message.event_type = "ski_pass_bought"
        outbox_message.payload = {
            "visitor_id": visitor_id,
            "type": new_ski_pass.type,
            "valid_from": new_ski_pass.valid_from,
            "valid_to": new_ski_pass.valid_to
        }
        outbox_message.processed = False

        db.session.add(outbox_message)
        db.session.commit()

        return jsonify({
            "id": new_ski_pass.id,
            "visitor_id": new_ski_pass.visitor_id,
            "type": new_ski_pass.type,
            "valid_from": new_ski_pass.valid_from.isoformat(),
            "valid_to": new_ski_pass.valid_to.isoformat()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@api_blueprint.route('/visitors/<int:visitor_id>/ski-passes', methods=['GET'])
def get_ski_passes(visitor_id):
    ski_passes = SkiPass.query.filter_by(visitor_id=visitor_id).all()
    return jsonify([{
        "id": sp.id,
        "visitor_id": sp.visitor_id,
        "type": sp.type,
        "valid_from": sp.valid_from.isoformat(),
        "valid_to": sp.valid_to.isoformat()
    } for sp in ski_passes]), 200


    