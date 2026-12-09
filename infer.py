def create_run(session, data):
    input_name = session.get_inputs()[0].name

    output = session.run(None, {input_name: data})
    return output[0][0]
