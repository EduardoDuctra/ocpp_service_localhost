class GetConfigurationFormat:
    @staticmethod
    def get_configuration():
        configuration = [
            {
                "readonly": False,
                "value": "false",
                "key": "AllowOfflineTxForUnknownId"
            },
            {
                "readonly": False,
                "value": "true",
                "key": "AuthorizationCacheEnabled"
            },
            {
                "readonly": True,
                "value": "false",
                "key": "AuthorizeRemoteTxRequests"
            },
            {
                "readonly": True,
                "value": "10",
                "key": "ChargeProfileMaxStackLevel"
            },
            {
                "readonly": True,
                "value": "Current",
                "key": "ChargingScheduleAllowedChargingRateUnit"
            },
            {
                "readonly": True,
                "value": "24",
                "key": "ChargingScheduleMaxPeriods"
            },
            {
                "readonly": False,
                "value": "0",
                "key": "ClockAlignedDataInterval"
            },
            {
                "readonly": False,
                "value": "30",
                "key": "ConnectionTimeOut"
            },
            {
                "readonly": False,
                "value": "Unknown",
                "key": "ConnectorPhaseRotation"
            },
            {
                "readonly": True,
                "value": "200",
                "key": "GetConfigurationMaxKeys"
            },
            {
                "readonly": False,
                "value": "300",
                "key": "HeartbeatInterval"
            },
            {
                "readonly": False,
                "value": "true",
                "key": "LocalAuthListEnabled"
            },
            {
                "readonly": True,
                "value": "10000",
                "key": "LocalAuthListMaxLength"
            },
            {
                "readonly": False,
                "value": "true",
                "key": "LocalAuthorizeOffline"
            },
            {
                "readonly": False,
                "value": "true",
                "key": "LocalPreAuthorize"
            },
            {
                "readonly": False,
                "value": "10",
                "key": "MaxChargingProfilesInstalled"
            },
            {
                "readonly": False,
                "value": "30",
                "key": "MeterValueSampleInterval"
            },
            {
                "readonly": False,
                "value": "Temperature",
                "key": "MeterValuesAlignedData"
            },
            {
                "readonly": False,
                "value": "Current.Import,Energy.Active.Import.Register,Power.Active.Import,SoC,Voltage",
                "key": "MeterValuesSampledData"
            },
            {
                "readonly": False,
                "value": "5",
                "key": "MinimumStatusDuration"
            },
            {
                "readonly": True,
                "value": "3",
                "key": "NumberOfConnectors"
            },
            {
                "readonly": True,
                "value": "false",
                "key": "ReserveConnectorZeroSupported"
            },
            {
                "readonly": False,
                "value": "5",
                "key": "ResetRetries"
            },
            {
                "readonly": True,
                "value": "1000",
                "key": "SendLocalListMaxLength"
            },
            {
                "readonly": False,
                "value": "false",
                "key": "StopTransactionOnEVSideDisconnect"
            },
            {
                "readonly": False,
                "value": "true",
                "key": "StopTransactionOnInvalidId"
            },
            {
                "readonly": False,
                "value": "",
                "key": "StopTxnAlignedData"
            },
            {
                "readonly": False,
                "value": "",
                "key": "StopTxnSampledData"
            },
            {
                "readonly": True,
                "value": "Core,LocalAuthListManagement,SmartCharging",
                "key": "SupportedFeatureProfiles"
            },
            {
                "readonly": False,
                "value": "10",
                "key": "TransactionMessageAttempts"
            },
            {
                "readonly": False,
                "value": "60",
                "key": "TransactionMessageRetryInterval"
            },
            {
                "readonly": False,
                "value": "true",
                "key": "UnlockConnectorOnEVSideDisconnect"
            },
            {
                "readonly": False,
                "value": "30",
                "key": "WebSocketPingInterval"
            },
            {
                "readonly": False,
                "value": "false",
                "key": "DiscardTxProfileWhenConnectionLoss"
            },
            {
                "readonly": False,
                "value": "",
                "key": "EvseChargingStationCertConfig"
            },
            {
                "readonly": False,
                "value": "",
                "key": "EVSEID.2"
            },
            {
                "readonly": False,
                "value": "",
                "key": "EvseV2GCertConfig"
            },
            {
                "readonly": False,
                "value": "300",
                "key": "FallbackDelay"
            },
            {
                "readonly": False,
                "value": "FREECHARGE_FALLBACK",
                "key": "FallbackMode"
            },
            {
                "readonly": False,
                "value": "false",
                "key": "FreevendEnabled"
            },
            {
                "readonly": False,
                "value": "NOA",
                "key": "FreevendIdTag"
            }
        ]
        return configuration
