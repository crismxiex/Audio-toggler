import comtypes
from comtypes import GUID, HRESULT, COMMETHOD
from ctypes import POINTER
from ctypes.wintypes import LPCWSTR, DWORD
from pycaw.pycaw import AudioUtilities, EDataFlow, ERole


class IPolicyConfig(comtypes.IUnknown):
    _iid_ = GUID("{F8679F50-850A-41CF-9C72-430F290290C8}")
    _methods_ = (
        # GetMixFormat
        COMMETHOD([], HRESULT, "GetMixFormat",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["out"], POINTER(comtypes.c_ulong), "ppFormat")),
        # GetDeviceFormat
        COMMETHOD([], HRESULT, "GetDeviceFormat",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["in"], DWORD, "bDefault"),
                  (["out"], POINTER(comtypes.c_ulong), "ppFormat")),
        # ResetDeviceFormat
        COMMETHOD([], HRESULT, "ResetDeviceFormat",
                  (["in"], LPCWSTR, "pszDeviceName")),
        # SetDeviceFormat
        COMMETHOD([], HRESULT, "SetDeviceFormat",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["in"], POINTER(comtypes.c_ulong), "pEndpointFormat"),
                  (["in"], POINTER(comtypes.c_ulong), "mixFormat")),
        # GetProcessingPeriod
        COMMETHOD([], HRESULT, "GetProcessingPeriod",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["in"], DWORD, "bDefault"),
                  (["out"], POINTER(comtypes.c_longlong), "pmftDefaultPeriod"),
                  (["out"], POINTER(comtypes.c_longlong), "pmftMinPeriod")),
        # SetProcessingPeriod
        COMMETHOD([], HRESULT, "SetProcessingPeriod",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["in"], POINTER(comtypes.c_longlong), "pmftPeriod")),
        # GetShareMode
        COMMETHOD([], HRESULT, "GetShareMode",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["out"], POINTER(DWORD), "pMode")),
        # SetShareMode
        COMMETHOD([], HRESULT, "SetShareMode",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["in"], POINTER(DWORD), "pMode")),
        # GetPropertyValue
        COMMETHOD([], HRESULT, "GetPropertyValue",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["in"], DWORD, "bFxStore"),
                  (["in"], POINTER(comtypes.c_ulong), "pKey"),
                  (["out"], POINTER(comtypes.c_ulong), "pv")),
        # SetPropertyValue
        COMMETHOD([], HRESULT, "SetPropertyValue",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["in"], DWORD, "bFxStore"),
                  (["in"], POINTER(comtypes.c_ulong), "pKey"),
                  (["in"], POINTER(comtypes.c_ulong), "pv")),
        # SetDefaultEndpoint
        COMMETHOD([], HRESULT, "SetDefaultEndpoint",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["in"], DWORD, "eRole")),
        # SetEndpointVisibility
        COMMETHOD([], HRESULT, "SetEndpointVisibility",
                  (["in"], LPCWSTR, "pszDeviceName"),
                  (["in"], DWORD, "bVisible")),
    )


class CPolicyConfigClient(comtypes.CoClass):
    _reg_clsid_ = GUID("{870AF99C-171D-4F9E-AF0D-E63DF40C2BC9}")
    _com_interfaces_ = [IPolicyConfig]


def get_output_devices():
    """Return list of (device_id, friendly_name) for active render endpoints."""
    devices = AudioUtilities.GetAllDevices()
    results = []
    for d in devices:
        if d.id and d.FriendlyName:
            # Filter to render (output) devices only
            try:
                ep = d.properties
            except Exception:
                ep = None
            results.append((d.id, d.FriendlyName))
    return results


def get_current_default():
    """Return the device ID of the current default render endpoint."""
    try:
        default = AudioUtilities.GetSpeakers()
        if default is None:
            return None
        return default.GetId()
    except Exception:
        return None


def set_default_device(device_id):
    """Set the default audio output device for all roles (console, multimedia, communications)."""
    policy_config = comtypes.CoCreateInstance(
        CPolicyConfigClient._reg_clsid_,
        IPolicyConfig,
        comtypes.CLSCTX_ALL,
    )
    # ERole: eConsole=0, eMultimedia=1, eCommunications=2
    for role in (0, 1, 2):
        policy_config.SetDefaultEndpoint(device_id, role)
