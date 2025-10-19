"""Verifiable Credential Validator Service.

Validates permissions/VC status including expiration, revocation, and limits.
Designed to integrate with Civic Pass API or similar VC providers.
"""
from typing import Dict, Any, Optional
from datetime import datetime
from decimal import Decimal
import structlog

logger = structlog.get_logger()


class VCValidator:
    """
    Verifiable Credential validator.

    Validates:
    - Expiration status
    - Revocation status
    - Daily volume limits
    - Biometric requirements for high-risk operations
    """

    def __init__(self):
        self.civic_api_url = None  # TODO: Configure Civic Pass API endpoint
        self.biometric_enabled = False

    async def validate_vc(
        self,
        permission_id: str,
        permissions: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Comprehensive VC validation.

        Args:
            permission_id: Permission/VC identifier
            permissions: Permission data

        Returns:
            Validation result with status and reasons
        """
        validation_result = {
            "valid": True,
            "permission_id": permission_id,
            "checked_at": datetime.utcnow().isoformat(),
            "checks": {},
            "warnings": [],
            "errors": []
        }

        # Check expiration
        expiration_check = self._check_expiration(permissions)
        validation_result["checks"]["expiration"] = expiration_check

        if not expiration_check["valid"]:
            validation_result["valid"] = False
            validation_result["errors"].append(expiration_check["reason"])

        # Check revocation
        revocation_check = self._check_revocation(permissions)
        validation_result["checks"]["revocation"] = revocation_check

        if not revocation_check["valid"]:
            validation_result["valid"] = False
            validation_result["errors"].append(revocation_check["reason"])

        # Check daily volume
        volume_check = self._check_daily_volume(permissions)
        validation_result["checks"]["daily_volume"] = volume_check

        if not volume_check["valid"]:
            validation_result["valid"] = False
            validation_result["errors"].append(volume_check["reason"])
        elif volume_check.get("warning"):
            validation_result["warnings"].append(volume_check["warning"])

        # Check Civic Pass status (if API available)
        if self.civic_api_url:
            civic_check = await self._check_civic_status(permission_id)
            validation_result["checks"]["civic_pass"] = civic_check

            if not civic_check["valid"]:
                validation_result["valid"] = False
                validation_result["errors"].append(civic_check["reason"])

        return validation_result

    def _check_expiration(self, permissions: Dict[str, Any]) -> Dict[str, Any]:
        """Check if permission has expired."""
        try:
            expires_at = permissions.get("expires_at")

            if not expires_at:
                return {
                    "valid": True,
                    "reason": "No expiration set"
                }

            # Parse expiration date
            if isinstance(expires_at, str):
                from dateutil import parser
                expires_at = parser.parse(expires_at)

            now = datetime.utcnow()

            if now > expires_at.replace(tzinfo=None):
                return {
                    "valid": False,
                    "reason": f"Permission expired at {expires_at.isoformat()}",
                    "expired_at": expires_at.isoformat()
                }

            # Warn if expiring soon (within 1 hour)
            time_until_expiry = (expires_at.replace(tzinfo=None) - now).total_seconds()

            if time_until_expiry < 3600:
                return {
                    "valid": True,
                    "warning": f"Permission expires in {int(time_until_expiry / 60)} minutes",
                    "expires_at": expires_at.isoformat()
                }

            return {
                "valid": True,
                "expires_at": expires_at.isoformat(),
                "time_until_expiry_seconds": time_until_expiry
            }

        except Exception as e:
            logger.error("Expiration check failed", error=str(e))
            return {
                "valid": False,
                "reason": f"Expiration check error: {str(e)}"
            }

    def _check_revocation(self, permissions: Dict[str, Any]) -> Dict[str, Any]:
        """Check if permission has been revoked."""
        try:
            revoked = permissions.get("revoked", False)

            if revoked:
                revoked_at = permissions.get("revoked_at")
                revoked_reason = permissions.get("revoked_reason", "Unknown")

                return {
                    "valid": False,
                    "reason": f"Permission revoked: {revoked_reason}",
                    "revoked_at": revoked_at,
                    "revoked_reason": revoked_reason
                }

            return {
                "valid": True,
                "reason": "Permission not revoked"
            }

        except Exception as e:
            logger.error("Revocation check failed", error=str(e))
            return {
                "valid": False,
                "reason": f"Revocation check error: {str(e)}"
            }

    def _check_daily_volume(self, permissions: Dict[str, Any]) -> Dict[str, Any]:
        """Check if daily volume limit has been exceeded."""
        try:
            daily_volume_used = Decimal(str(permissions.get("daily_volume_used", 0)))
            max_daily_volume = Decimal(str(permissions.get("max_daily_volume", float("inf"))))

            if daily_volume_used >= max_daily_volume:
                return {
                    "valid": False,
                    "reason": f"Daily volume limit exceeded: {daily_volume_used} / {max_daily_volume}",
                    "used": float(daily_volume_used),
                    "max": float(max_daily_volume)
                }

            # Warn if approaching limit (>80%)
            usage_percent = (daily_volume_used / max_daily_volume) * 100 if max_daily_volume > 0 else 0

            if usage_percent > 80:
                return {
                    "valid": True,
                    "warning": f"Daily volume at {usage_percent:.1f}% of limit",
                    "used": float(daily_volume_used),
                    "max": float(max_daily_volume),
                    "remaining": float(max_daily_volume - daily_volume_used)
                }

            return {
                "valid": True,
                "used": float(daily_volume_used),
                "max": float(max_daily_volume),
                "remaining": float(max_daily_volume - daily_volume_used),
                "usage_percent": float(usage_percent)
            }

        except Exception as e:
            logger.error("Daily volume check failed", error=str(e))
            return {
                "valid": False,
                "reason": f"Daily volume check error: {str(e)}"
            }

    async def _check_civic_status(self, permission_id: str) -> Dict[str, Any]:
        """
        Check Civic Pass status via API.

        TODO: Implement actual Civic Pass API integration
        https://docs.civic.com/civic-pass/integration-guide
        """
        try:
            if not self.civic_api_url:
                return {
                    "valid": True,
                    "reason": "Civic API not configured"
                }

            # TODO: Implement actual Civic API call
            # Example:
            # async with httpx.AsyncClient() as client:
            #     response = await client.get(
            #         f"{self.civic_api_url}/passes/{permission_id}",
            #         headers={"Authorization": f"Bearer {civic_api_key}"}
            #     )
            #     civic_data = response.json()
            #
            #     if civic_data["status"] == "ACTIVE":
            #         return {"valid": True, "civic_status": "ACTIVE"}
            #     else:
            #         return {
            #             "valid": False,
            #             "reason": f"Civic Pass status: {civic_data['status']}"
            #         }

            return {
                "valid": True,
                "reason": "Civic API check not implemented"
            }

        except Exception as e:
            logger.error("Civic status check failed", error=str(e))
            return {
                "valid": False,
                "reason": f"Civic API error: {str(e)}"
            }

    async def require_biometric_confirmation(
        self,
        user_id: str,
        operation: str,
        risk_level: str = "high"
    ) -> Dict[str, Any]:
        """
        Require biometric confirmation for high-risk operations.

        TODO: Integrate with Civic Pass biometric verification
        """
        try:
            if not self.biometric_enabled:
                logger.warning(
                    "Biometric confirmation requested but not enabled",
                    user_id=user_id,
                    operation=operation
                )
                return {
                    "confirmed": True,
                    "reason": "Biometric not enabled (bypassed)"
                }

            # TODO: Implement actual biometric verification
            # This would typically involve:
            # 1. Sending push notification to user's device
            # 2. User provides biometric (fingerprint, face ID)
            # 3. Civic verifies and returns confirmation

            logger.info(
                "Biometric confirmation required",
                user_id=user_id,
                operation=operation,
                risk_level=risk_level
            )

            return {
                "confirmed": False,
                "reason": "Biometric verification not implemented",
                "required": True,
                "risk_level": risk_level
            }

        except Exception as e:
            logger.error("Biometric confirmation failed", error=str(e))
            return {
                "confirmed": False,
                "reason": f"Biometric error: {str(e)}"
            }

    def validate_trade_constraints(
        self,
        trade: Dict[str, Any],
        permissions: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate trade against permission constraints.

        Checks:
        - Trade size within limits
        - Protocol is allowed
        - Token is allowed
        - Action is allowed
        """
        validation = {
            "valid": True,
            "violations": []
        }

        # Check trade size
        max_trade_size = Decimal(str(permissions.get("max_trade_size", float("inf"))))
        trade_amount = Decimal(str(trade.get("amount", 0)))

        if trade_amount > max_trade_size:
            validation["valid"] = False
            validation["violations"].append({
                "constraint": "max_trade_size",
                "limit": float(max_trade_size),
                "actual": float(trade_amount)
            })

        # Check protocol
        allowed_protocols = permissions.get("allowed_protocols", [])
        trade_dex = trade.get("dex")

        if trade_dex and allowed_protocols and trade_dex not in allowed_protocols:
            validation["valid"] = False
            validation["violations"].append({
                "constraint": "allowed_protocols",
                "allowed": allowed_protocols,
                "actual": trade_dex
            })

        # Check action
        allowed_actions = permissions.get("allowed_actions", [])
        trade_action = trade.get("action")

        if trade_action and allowed_actions and trade_action not in allowed_actions:
            validation["valid"] = False
            validation["violations"].append({
                "constraint": "allowed_actions",
                "allowed": allowed_actions,
                "actual": trade_action
            })

        # Check tokens
        allowed_tokens = permissions.get("allowed_tokens", [])

        if allowed_tokens:
            trade_tokens = []

            if "from_token" in trade:
                trade_tokens.append(trade["from_token"])
            if "to_token" in trade:
                trade_tokens.append(trade["to_token"])
            if "token_a" in trade:
                trade_tokens.append(trade["token_a"])
            if "token_b" in trade:
                trade_tokens.append(trade["token_b"])

            for token in trade_tokens:
                if token not in allowed_tokens:
                    validation["valid"] = False
                    validation["violations"].append({
                        "constraint": "allowed_tokens",
                        "allowed": allowed_tokens,
                        "actual": token
                    })

        return validation


# Global service instance
vc_validator = VCValidator()
