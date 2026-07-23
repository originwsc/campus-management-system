def success_response(data=None, msg="success", code=200):
    return {"code": code, "msg": msg, "data": data}

def error_response(code=400, msg="参数错误", data=None):
    return {"code": code, "msg": msg, "data": data}

def paged_response(page, size, total, records):
    return {
        "page": page,
        "size": size,
        "total": total,
        "pages": (total + size - 1) // size,
        "records": records
    }
