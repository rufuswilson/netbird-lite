#include "netbird_lite_component.h"
#include <netbird_lite.h>
#include "esphome/components/network/util.h"
#include "esphome/core/application.h"
#include "esphome/core/log.h"

namespace esphome::netbird_lite {

static const char *const TAG = "netbird_lite";

void NetBirdLite::loop() {
  if (this->start_attempted_ || !network::is_connected())
    return;
  this->start_attempted_ = true;
  nbl_config_t config{};
  config.management_url = this->management_url_.c_str();
  config.setup_key = this->setup_key_.empty() ? nullptr : this->setup_key_.c_str();
  const std::string hostname = this->hostname_.empty() ? App.get_name().str().substr(0, 39) : this->hostname_;
  config.hostname = hostname.c_str();
  const esp_err_t err = nbl_start(&config);
  if (err != ESP_OK) {
    ESP_LOGE(TAG, "Could not start NetBird: %s", esp_err_to_name(err));
    this->mark_failed();
  } else {
    ESP_LOGI(TAG, "NetBird client started");
  }
}

void NetBirdLite::dump_config() {
  ESP_LOGCONFIG(TAG, "NetBird Lite:");
  ESP_LOGCONFIG(TAG, "  Management URL: %s", this->management_url_.c_str());
  const std::string hostname = this->hostname_.empty() ? App.get_name().str().substr(0, 39) : this->hostname_;
  ESP_LOGCONFIG(TAG, "  Hostname: %s", hostname.c_str());
}

}  // namespace esphome::netbird_lite

