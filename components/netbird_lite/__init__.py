"""ESPHome integration for the netbird-lite ESP-IDF component."""

from urllib.parse import urlsplit

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components.esp32 import add_idf_component, add_idf_sdkconfig_option, add_src_cmake, request_tls

DEPENDENCIES = ["network"]
CODEOWNERS = []

CONF_MANAGEMENT_URL = "management_url"
CONF_SETUP_KEY = "setup_key"
CONF_HOSTNAME = "hostname"

netbird_ns = cg.esphome_ns.namespace("netbird_lite")
NetBirdLite = netbird_ns.class_("NetBirdLite", cg.Component)


def _bounded_string(max_bytes, allow_empty=False):
    def validate(value):
        value = cv.string_strict(value)
        if (not allow_empty and not value) or "\0" in value or len(value.encode("utf-8")) > max_bytes:
            raise cv.Invalid(f"Must be a non-empty string of at most {max_bytes} UTF-8 bytes")
        return value

    return validate


def _management_url(value):
    value = _bounded_string(127)(value)
    try:
        parsed = urlsplit(value)
        port = parsed.port
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
                or parsed.password is not None or parsed.query or parsed.fragment
                or parsed.path not in ("", "/") or ":" in parsed.hostname
                or len(parsed.hostname.encode("utf-8")) > 95
                or any(c.isspace() for c in value) or parsed.netloc.endswith(":")
                or (port is not None and not 1 <= port <= 65535)):
            raise ValueError
    except ValueError as err:
        raise cv.Invalid("Expected https://hostname with an optional port") from err
    return value


CONFIG_SCHEMA = cv.All(
    cv.Schema({
        cv.GenerateID(): cv.declare_id(NetBirdLite),
        cv.Required(CONF_MANAGEMENT_URL): _management_url,
        cv.Optional(CONF_SETUP_KEY): cv.sensitive(_bounded_string(63)),
        cv.Optional(CONF_HOSTNAME): _bounded_string(39),
    }).extend(cv.COMPONENT_SCHEMA),
    cv.only_on_esp32,
    cv.only_with_framework("esp-idf"),
)


async def to_code(config):
    request_tls()
    add_idf_component(name="insight-it-gmbh/netbird_lite", ref="0.3.0")
    # 0.3.0 exports TweetNaCl's randombytes hook, which collides with libsodium.
    # Rename both its definition and its TweetNaCl reference in this target only.
    add_src_cmake("""\
idf_component_get_property(netbird_lite_lib insight-it-gmbh__netbird_lite COMPONENT_LIB)
target_compile_definitions(${netbird_lite_lib} PRIVATE randombytes=nbl_tweetnacl_randombytes)
""")
    add_idf_sdkconfig_option("CONFIG_MBEDTLS_CERTIFICATE_BUNDLE", True)
    add_idf_sdkconfig_option("CONFIG_MBEDTLS_SSL_ALPN", True)
    var = cg.new_Pvariable(config["id"])
    await cg.register_component(var, config)
    cg.add(var.set_management_url(config[CONF_MANAGEMENT_URL]))
    if CONF_SETUP_KEY in config:
        cg.add(var.set_setup_key(config[CONF_SETUP_KEY]))
    if CONF_HOSTNAME in config:
        cg.add(var.set_hostname(config[CONF_HOSTNAME]))


