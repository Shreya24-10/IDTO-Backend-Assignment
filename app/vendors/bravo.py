def get_bravo_response(scenario):

    responses = {

        "B1": {
            "statuscode": 200,
            "result": {
                "pan_number": "ABCDE1234F",
                "name": "RAHUL KUMAR",
                "status": "Existing and Valid"
            },
            "requestId": "B-77"
        },

        "B2": {
            "statuscode": 101,
            "message": "No record found",
            "result": {}
        },

        "B3": {
            "statuscode": 200,
            "result": {
                "pan_number": "ABCDE1234F"
            }
        },

        "B4": "<html><body>502 Bad Gateway</body></html>"

    }

    return responses.get(scenario)