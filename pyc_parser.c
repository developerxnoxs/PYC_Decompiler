#include <Python.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    unsigned int magic_number;
    unsigned int timestamp;
    unsigned int file_size;
} PycFileInfo;

static unsigned int read_magic_number(FILE *fp) {
    unsigned char buffer[4];
    if (fread(buffer, 1, 4, fp) != 4) {
        return 0;
    }
    return buffer[0] | (buffer[1] << 8) | (buffer[2] << 16) | (buffer[3] << 24);
}

static PyObject* parse_pyc_file(PyObject *self, PyObject *args) {
    const char *filename;
    FILE *fp;
    PycFileInfo info;
    PyObject *result_dict;
    
    if (!PyArg_ParseTuple(args, "s", &filename)) {
        return NULL;
    }
    
    fp = fopen(filename, "rb");
    if (!fp) {
        PyErr_SetString(PyExc_IOError, "Tidak dapat membuka file");
        return NULL;
    }
    
    info.magic_number = read_magic_number(fp);
    
    if (fread(&info.timestamp, 4, 1, fp) != 1) {
        fclose(fp);
        PyErr_SetString(PyExc_IOError, "Tidak dapat membaca timestamp");
        return NULL;
    }
    
    if (fread(&info.file_size, 4, 1, fp) != 1) {
        info.file_size = 0;
    }
    
    fclose(fp);
    
    result_dict = PyDict_New();
    if (!result_dict) {
        return NULL;
    }
    
    PyObject *magic = PyLong_FromUnsignedLong(info.magic_number);
    PyObject *timestamp = PyLong_FromUnsignedLong(info.timestamp);
    PyObject *filesize = PyLong_FromUnsignedLong(info.file_size);
    PyObject *fname = PyUnicode_FromString(filename);
    
    PyDict_SetItemString(result_dict, "magic_number", magic);
    PyDict_SetItemString(result_dict, "timestamp", timestamp);
    PyDict_SetItemString(result_dict, "file_size", filesize);
    PyDict_SetItemString(result_dict, "filename", fname);
    
    Py_DECREF(magic);
    Py_DECREF(timestamp);
    Py_DECREF(filesize);
    Py_DECREF(fname);
    
    return result_dict;
}

static PyObject* get_bytecode_info(PyObject *self, PyObject *args) {
    PyObject *code_obj;
    PyObject *result_dict;
    
    if (!PyArg_ParseTuple(args, "O", &code_obj)) {
        return NULL;
    }
    
    if (!PyCode_Check(code_obj)) {
        PyErr_SetString(PyExc_TypeError, "Argumen harus berupa code object");
        return NULL;
    }
    
    result_dict = PyDict_New();
    if (!result_dict) {
        return NULL;
    }
    
    PyObject *co_argcount = PyObject_GetAttrString(code_obj, "co_argcount");
    PyObject *co_nlocals = PyObject_GetAttrString(code_obj, "co_nlocals");
    PyObject *co_stacksize = PyObject_GetAttrString(code_obj, "co_stacksize");
    PyObject *co_flags = PyObject_GetAttrString(code_obj, "co_flags");
    PyObject *co_code = PyObject_GetAttrString(code_obj, "co_code");
    PyObject *co_consts = PyObject_GetAttrString(code_obj, "co_consts");
    PyObject *co_names = PyObject_GetAttrString(code_obj, "co_names");
    PyObject *co_varnames = PyObject_GetAttrString(code_obj, "co_varnames");
    PyObject *co_filename = PyObject_GetAttrString(code_obj, "co_filename");
    PyObject *co_name = PyObject_GetAttrString(code_obj, "co_name");
    PyObject *co_firstlineno = PyObject_GetAttrString(code_obj, "co_firstlineno");
    
    if (co_argcount) PyDict_SetItemString(result_dict, "co_argcount", co_argcount);
    if (co_nlocals) PyDict_SetItemString(result_dict, "co_nlocals", co_nlocals);
    if (co_stacksize) PyDict_SetItemString(result_dict, "co_stacksize", co_stacksize);
    if (co_flags) PyDict_SetItemString(result_dict, "co_flags", co_flags);
    if (co_code) PyDict_SetItemString(result_dict, "co_code", co_code);
    if (co_consts) PyDict_SetItemString(result_dict, "co_consts", co_consts);
    if (co_names) PyDict_SetItemString(result_dict, "co_names", co_names);
    if (co_varnames) PyDict_SetItemString(result_dict, "co_varnames", co_varnames);
    if (co_filename) PyDict_SetItemString(result_dict, "co_filename", co_filename);
    if (co_name) PyDict_SetItemString(result_dict, "co_name", co_name);
    if (co_firstlineno) PyDict_SetItemString(result_dict, "co_firstlineno", co_firstlineno);
    
    Py_XDECREF(co_argcount);
    Py_XDECREF(co_nlocals);
    Py_XDECREF(co_stacksize);
    Py_XDECREF(co_flags);
    Py_XDECREF(co_code);
    Py_XDECREF(co_consts);
    Py_XDECREF(co_names);
    Py_XDECREF(co_varnames);
    Py_XDECREF(co_filename);
    Py_XDECREF(co_name);
    Py_XDECREF(co_firstlineno);
    
    return result_dict;
}

static PyMethodDef PycParserMethods[] = {
    {"parse_pyc_file", parse_pyc_file, METH_VARARGS, 
     "Parse file .pyc dan return informasi header"},
    {"get_bytecode_info", get_bytecode_info, METH_VARARGS,
     "Ekstrak informasi dari code object"},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef pycparsermodule = {
    PyModuleDef_HEAD_INIT,
    "pyc_parser",
    "Python Bytecode Parser menggunakan C",
    -1,
    PycParserMethods
};

PyMODINIT_FUNC PyInit_pyc_parser(void) {
    return PyModule_Create(&pycparsermodule);
}
