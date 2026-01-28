import React from 'react';
import {
	AbsoluteFill,
	Sequence,
	useCurrentFrame,
	useVideoConfig,
	interpolate,
	spring,
} from 'remotion';

// Color palette
const COLORS = {
	blue: '#4169E1',
	lightBlue: '#6B8DD6',
	darkBlue: '#2E4DA7',
	white: '#FFFFFF',
	black: '#1A1A2E',
	gray: '#F5F5F7',
	accent: '#5B7FD6',
};

// Scraper sources
const SCRAPERS = [
	'YCombinator',
	'Twitter/X',
	'LinkedIn Jobs',
	'Post Engagement',
	'Product Hunt',
	'Google Maps',
	'Reddit',
	'Slack Groups',
	'Skool Members',
	'Google Trends',
	'Tech Stack',
	'G2 Reviews',
	'LinkedIn Signals',
	'Instagram',
	'Funding Data',
	'M&A Alerts',
	'Google Ads',
	'Facebook Ads',
	'YouTube Comments',
	'LinkedIn Ads',
	'LinkedIn Groups',
	'WhatsApp Groups',
	'Facebook Groups',
	'Crunchbase',
];

// Logo Component
const Logo: React.FC<{scale?: number}> = ({scale = 1}) => {
	return (
		<div
			style={{
				display: 'flex',
				alignItems: 'center',
				gap: 12 * scale,
				fontFamily: 'system-ui, sans-serif',
			}}
		>
			<svg
				width={40 * scale}
				height={40 * scale}
				viewBox="0 0 40 40"
				fill="none"
			>
				<path
					d="M20 5L35 15V30L20 40L5 30V15L20 5Z"
					fill={COLORS.blue}
					opacity={0.9}
				/>
				<path d="M20 12L28 17V27L20 32L12 27V17L20 12Z" fill={COLORS.white} />
				<circle cx="20" cy="22" r="4" fill={COLORS.blue} />
			</svg>
			<span
				style={{
					fontSize: 32 * scale,
					fontWeight: 700,
					color: COLORS.black,
				}}
			>
				Intent
				<span style={{color: COLORS.blue}}>Lea</span>
			</span>
		</div>
	);
};

// Scene 1: Hero Opening
const HeroScene: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	const logoScale = spring({fps, frame, config: {damping: 200}});
	const logoOpacity = interpolate(frame, [0, 20], [0, 1], {
		extrapolateRight: 'clamp',
	});

	const titleOpacity = interpolate(frame, [25, 45], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});
	const titleY = interpolate(frame, [25, 50], [40, 0], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});

	const buyersScale = spring({
		fps,
		frame: frame - 50,
		config: {damping: 12, stiffness: 100},
	});

	const subtitleOpacity = interpolate(frame, [70, 90], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});

	return (
		<AbsoluteFill
			style={{
				background: `linear-gradient(135deg, ${COLORS.gray} 0%, ${COLORS.white} 100%)`,
				justifyContent: 'center',
				alignItems: 'center',
			}}
		>
			{/* Animated background shapes */}
			<div
				style={{
					position: 'absolute',
					width: 400,
					height: 400,
					borderRadius: '50%',
					background: `radial-gradient(circle, ${COLORS.blue}15 0%, transparent 70%)`,
					top: -100,
					right: -100,
					transform: `scale(${1 + frame * 0.002})`,
				}}
			/>
			<div
				style={{
					position: 'absolute',
					width: 300,
					height: 300,
					borderRadius: '50%',
					background: `radial-gradient(circle, ${COLORS.blue}10 0%, transparent 70%)`,
					bottom: -50,
					left: -50,
					transform: `scale(${1 + frame * 0.003})`,
				}}
			/>

			<div
				style={{
					display: 'flex',
					flexDirection: 'column',
					alignItems: 'center',
					gap: 40,
				}}
			>
				{/* Logo */}
				<div
					style={{
						opacity: logoOpacity,
						transform: `scale(${logoScale})`,
					}}
				>
					<Logo scale={1.5} />
				</div>

				{/* Main Title */}
				<div
					style={{
						opacity: titleOpacity,
						transform: `translateY(${titleY}px)`,
						textAlign: 'center',
					}}
				>
					<h1
						style={{
							fontSize: 72,
							fontWeight: 800,
							fontFamily: 'system-ui, sans-serif',
							color: COLORS.black,
							margin: 0,
							lineHeight: 1.2,
						}}
					>
						Find{' '}
						<span
							style={{
								color: COLORS.blue,
								fontStyle: 'italic',
								transform: `scale(${Math.max(0, buyersScale)})`,
								display: 'inline-block',
							}}
						>
							Buyers
						</span>{' '}
						before they
						<br />
						find your{' '}
						<span style={{color: COLORS.blue, fontStyle: 'italic'}}>
							competitors.
						</span>
					</h1>
				</div>

				{/* Subtitle */}
				<p
					style={{
						opacity: subtitleOpacity,
						fontSize: 24,
						color: COLORS.black,
						fontFamily: 'system-ui, sans-serif',
						margin: 0,
						opacity: subtitleOpacity * 0.7,
					}}
				>
					From signals existing to building list with ready to close leads.
				</p>
			</div>
		</AbsoluteFill>
	);
};

// Scene 2: ICP Input
const ICPScene: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	const cardScale = spring({fps, frame, config: {damping: 200}});
	const cardOpacity = interpolate(frame, [0, 20], [0, 1], {
		extrapolateRight: 'clamp',
	});

	const typingProgress = Math.min(frame / 2, 40);
	const icpText = 'B2B SaaS founders who recently raised Series A...'.slice(
		0,
		Math.floor(typingProgress)
	);

	const cursorOpacity = Math.sin(frame * 0.3) > 0 ? 1 : 0;

	return (
		<AbsoluteFill
			style={{
				background: COLORS.white,
				justifyContent: 'center',
				alignItems: 'center',
			}}
		>
			<div
				style={{
					display: 'flex',
					flexDirection: 'column',
					alignItems: 'center',
					gap: 30,
					opacity: cardOpacity,
					transform: `scale(${cardScale})`,
				}}
			>
				{/* Step indicator */}
				<div
					style={{
						display: 'flex',
						alignItems: 'center',
						gap: 10,
						background: COLORS.blue,
						padding: '10px 24px',
						borderRadius: 30,
					}}
				>
					<span
						style={{
							fontSize: 18,
							fontWeight: 700,
							color: COLORS.white,
							fontFamily: 'system-ui, sans-serif',
						}}
					>
						STEP 1
					</span>
				</div>

				<h2
					style={{
						fontSize: 48,
						fontWeight: 700,
						color: COLORS.black,
						fontFamily: 'system-ui, sans-serif',
						margin: 0,
					}}
				>
					Define Your{' '}
					<span style={{color: COLORS.blue}}>Ideal Customer</span>
				</h2>

				{/* ICP Input Card */}
				<div
					style={{
						width: 800,
						padding: 40,
						background: COLORS.white,
						borderRadius: 20,
						boxShadow: '0 20px 60px rgba(0,0,0,0.1)',
						border: `2px solid ${COLORS.gray}`,
					}}
				>
					<label
						style={{
							fontSize: 14,
							fontWeight: 600,
							color: COLORS.black,
							opacity: 0.6,
							fontFamily: 'system-ui, sans-serif',
							marginBottom: 12,
							display: 'block',
						}}
					>
						DESCRIBE YOUR ICP
					</label>
					<div
						style={{
							fontSize: 24,
							color: COLORS.black,
							fontFamily: 'system-ui, sans-serif',
							minHeight: 60,
							display: 'flex',
							alignItems: 'center',
						}}
					>
						{icpText}
						<span
							style={{
								width: 3,
								height: 30,
								background: COLORS.blue,
								marginLeft: 2,
								opacity: cursorOpacity,
							}}
						/>
					</div>
				</div>
			</div>
		</AbsoluteFill>
	);
};

// Scene 3: Scrapers Showcase
const ScrapersScene: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	const headerOpacity = interpolate(frame, [0, 20], [0, 1], {
		extrapolateRight: 'clamp',
	});

	return (
		<AbsoluteFill
			style={{
				background: `linear-gradient(180deg, ${COLORS.black} 0%, #2A2A4A 100%)`,
				justifyContent: 'center',
				alignItems: 'center',
				padding: 60,
			}}
		>
			<div
				style={{
					display: 'flex',
					flexDirection: 'column',
					alignItems: 'center',
					gap: 40,
					width: '100%',
				}}
			>
				{/* Header */}
				<div style={{textAlign: 'center', opacity: headerOpacity}}>
					<div
						style={{
							display: 'inline-flex',
							alignItems: 'center',
							gap: 10,
							background: COLORS.blue,
							padding: '10px 24px',
							borderRadius: 30,
							marginBottom: 20,
						}}
					>
						<span
							style={{
								fontSize: 18,
								fontWeight: 700,
								color: COLORS.white,
								fontFamily: 'system-ui, sans-serif',
							}}
						>
							STEP 2
						</span>
					</div>
					<h2
						style={{
							fontSize: 48,
							fontWeight: 700,
							color: COLORS.white,
							fontFamily: 'system-ui, sans-serif',
							margin: 0,
						}}
					>
						Choose from{' '}
						<span style={{color: COLORS.lightBlue}}>24+ Intent Signals</span>
					</h2>
				</div>

				{/* Scrapers Grid */}
				<div
					style={{
						display: 'flex',
						flexWrap: 'wrap',
						gap: 16,
						justifyContent: 'center',
						maxWidth: 1200,
					}}
				>
					{SCRAPERS.map((scraper, index) => {
						const delay = index * 2;
						const itemOpacity = interpolate(frame - delay, [20, 35], [0, 1], {
							extrapolateLeft: 'clamp',
							extrapolateRight: 'clamp',
						});
						const itemScale = spring({
							fps,
							frame: frame - delay - 20,
							config: {damping: 200},
						});

						return (
							<div
								key={scraper}
								style={{
									padding: '14px 24px',
									background: `${COLORS.white}10`,
									borderRadius: 12,
									border: `1px solid ${COLORS.white}20`,
									opacity: itemOpacity,
									transform: `scale(${Math.max(0.8, itemScale)})`,
								}}
							>
								<span
									style={{
										fontSize: 16,
										fontWeight: 500,
										color: COLORS.white,
										fontFamily: 'system-ui, sans-serif',
									}}
								>
									{scraper}
								</span>
							</div>
						);
					})}
				</div>
			</div>
		</AbsoluteFill>
	);
};

// Scene 4: Results
const ResultsScene: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	const cardOpacity = interpolate(frame, [0, 20], [0, 1], {
		extrapolateRight: 'clamp',
	});

	const leads = [
		{name: 'Sarah Chen', title: 'CEO at TechFlow', email: 's.chen@techflow.io'},
		{name: 'Mike Roberts', title: 'Founder at ScaleUp', email: 'm.roberts@scaleup.co'},
		{name: 'Lisa Park', title: 'CTO at DataSync', email: 'lisa@datasync.com'},
		{name: 'James Wilson', title: 'VP Sales at GrowthLab', email: 'j.wilson@growthlab.io'},
	];

	return (
		<AbsoluteFill
			style={{
				background: COLORS.white,
				justifyContent: 'center',
				alignItems: 'center',
			}}
		>
			<div
				style={{
					display: 'flex',
					flexDirection: 'column',
					alignItems: 'center',
					gap: 30,
					opacity: cardOpacity,
				}}
			>
				{/* Step indicator */}
				<div
					style={{
						display: 'flex',
						alignItems: 'center',
						gap: 10,
						background: COLORS.blue,
						padding: '10px 24px',
						borderRadius: 30,
					}}
				>
					<span
						style={{
							fontSize: 18,
							fontWeight: 700,
							color: COLORS.white,
							fontFamily: 'system-ui, sans-serif',
						}}
					>
						STEP 3
					</span>
				</div>

				<h2
					style={{
						fontSize: 48,
						fontWeight: 700,
						color: COLORS.black,
						fontFamily: 'system-ui, sans-serif',
						margin: 0,
						textAlign: 'center',
					}}
				>
					Get <span style={{color: COLORS.blue}}>Decision Makers</span> with
					<br />
					LinkedIn & Email
				</h2>

				{/* Results Table */}
				<div
					style={{
						width: 900,
						background: COLORS.white,
						borderRadius: 20,
						boxShadow: '0 20px 60px rgba(0,0,0,0.1)',
						overflow: 'hidden',
						border: `1px solid ${COLORS.gray}`,
					}}
				>
					{/* Header */}
					<div
						style={{
							display: 'flex',
							padding: '16px 24px',
							background: COLORS.gray,
							borderBottom: `1px solid ${COLORS.gray}`,
						}}
					>
						<span
							style={{
								flex: 1,
								fontSize: 14,
								fontWeight: 700,
								color: COLORS.black,
								opacity: 0.6,
								fontFamily: 'system-ui, sans-serif',
							}}
						>
							NAME
						</span>
						<span
							style={{
								flex: 1,
								fontSize: 14,
								fontWeight: 700,
								color: COLORS.black,
								opacity: 0.6,
								fontFamily: 'system-ui, sans-serif',
							}}
						>
							TITLE
						</span>
						<span
							style={{
								flex: 1,
								fontSize: 14,
								fontWeight: 700,
								color: COLORS.black,
								opacity: 0.6,
								fontFamily: 'system-ui, sans-serif',
							}}
						>
							EMAIL
						</span>
					</div>

					{/* Rows */}
					{leads.map((lead, index) => {
						const rowDelay = index * 10;
						const rowOpacity = interpolate(frame - rowDelay, [30, 45], [0, 1], {
							extrapolateLeft: 'clamp',
							extrapolateRight: 'clamp',
						});
						const rowX = interpolate(frame - rowDelay, [30, 45], [30, 0], {
							extrapolateLeft: 'clamp',
							extrapolateRight: 'clamp',
						});

						return (
							<div
								key={lead.email}
								style={{
									display: 'flex',
									padding: '20px 24px',
									borderBottom: `1px solid ${COLORS.gray}`,
									opacity: rowOpacity,
									transform: `translateX(${rowX}px)`,
								}}
							>
								<span
									style={{
										flex: 1,
										fontSize: 16,
										fontWeight: 600,
										color: COLORS.black,
										fontFamily: 'system-ui, sans-serif',
									}}
								>
									{lead.name}
								</span>
								<span
									style={{
										flex: 1,
										fontSize: 16,
										color: COLORS.black,
										opacity: 0.7,
										fontFamily: 'system-ui, sans-serif',
									}}
								>
									{lead.title}
								</span>
								<span
									style={{
										flex: 1,
										fontSize: 16,
										color: COLORS.blue,
										fontFamily: 'system-ui, sans-serif',
									}}
								>
									{lead.email}
								</span>
							</div>
						);
					})}
				</div>

				{/* Download button */}
				<div
					style={{
						display: 'flex',
						alignItems: 'center',
						gap: 12,
						padding: '16px 32px',
						background: COLORS.blue,
						borderRadius: 12,
						opacity: interpolate(frame, [80, 95], [0, 1], {
							extrapolateLeft: 'clamp',
							extrapolateRight: 'clamp',
						}),
						transform: `scale(${spring({fps, frame: frame - 80, config: {damping: 200}})})`,
					}}
				>
					<span
						style={{
							fontSize: 18,
							fontWeight: 600,
							color: COLORS.white,
							fontFamily: 'system-ui, sans-serif',
						}}
					>
						Download CSV
					</span>
				</div>
			</div>
		</AbsoluteFill>
	);
};

// Scene 5: Email Verification
const VerificationScene: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	const cardOpacity = interpolate(frame, [0, 20], [0, 1], {
		extrapolateRight: 'clamp',
	});

	const emails = [
		{email: 's.chen@techflow.io', verified: true},
		{email: 'm.roberts@scaleup.co', verified: true},
		{email: 'lisa@datasync.com', verified: true},
		{email: 'j.wilson@growthlab.io', verified: false},
	];

	return (
		<AbsoluteFill
			style={{
				background: COLORS.gray,
				justifyContent: 'center',
				alignItems: 'center',
			}}
		>
			<div
				style={{
					display: 'flex',
					flexDirection: 'column',
					alignItems: 'center',
					gap: 30,
					opacity: cardOpacity,
				}}
			>
				{/* Step indicator */}
				<div
					style={{
						display: 'flex',
						alignItems: 'center',
						gap: 10,
						background: COLORS.blue,
						padding: '10px 24px',
						borderRadius: 30,
					}}
				>
					<span
						style={{
							fontSize: 18,
							fontWeight: 700,
							color: COLORS.white,
							fontFamily: 'system-ui, sans-serif',
						}}
					>
						STEP 4
					</span>
				</div>

				<h2
					style={{
						fontSize: 48,
						fontWeight: 700,
						color: COLORS.black,
						fontFamily: 'system-ui, sans-serif',
						margin: 0,
						textAlign: 'center',
					}}
				>
					<span style={{color: COLORS.blue}}>Verify Emails</span> to Reduce
					<br />
					Bounce Rate
				</h2>

				{/* Verification Cards */}
				<div
					style={{
						display: 'flex',
						flexDirection: 'column',
						gap: 12,
						width: 600,
					}}
				>
					{emails.map((item, index) => {
						const rowDelay = index * 12;
						const checkScale = spring({
							fps,
							frame: frame - rowDelay - 30,
							config: {damping: 12, stiffness: 200},
						});
						const rowOpacity = interpolate(frame - rowDelay, [20, 35], [0, 1], {
							extrapolateLeft: 'clamp',
							extrapolateRight: 'clamp',
						});

						return (
							<div
								key={item.email}
								style={{
									display: 'flex',
									alignItems: 'center',
									justifyContent: 'space-between',
									padding: '20px 28px',
									background: COLORS.white,
									borderRadius: 16,
									boxShadow: '0 4px 20px rgba(0,0,0,0.05)',
									opacity: rowOpacity,
								}}
							>
								<span
									style={{
										fontSize: 18,
										color: COLORS.black,
										fontFamily: 'system-ui, sans-serif',
									}}
								>
									{item.email}
								</span>
								<div
									style={{
										width: 32,
										height: 32,
										borderRadius: '50%',
										background: item.verified ? '#22C55E' : '#EF4444',
										display: 'flex',
										alignItems: 'center',
										justifyContent: 'center',
										transform: `scale(${Math.max(0, checkScale)})`,
									}}
								>
									<span
										style={{
											color: COLORS.white,
											fontSize: 18,
											fontWeight: 700,
										}}
									>
										{item.verified ? '✓' : '✗'}
									</span>
								</div>
							</div>
						);
					})}
				</div>

				{/* Stats */}
				<div
					style={{
						display: 'flex',
						gap: 40,
						marginTop: 20,
						opacity: interpolate(frame, [80, 95], [0, 1], {
							extrapolateLeft: 'clamp',
							extrapolateRight: 'clamp',
						}),
					}}
				>
					<div style={{textAlign: 'center'}}>
						<div
							style={{
								fontSize: 48,
								fontWeight: 800,
								color: '#22C55E',
								fontFamily: 'system-ui, sans-serif',
							}}
						>
							75%
						</div>
						<div
							style={{
								fontSize: 16,
								color: COLORS.black,
								opacity: 0.6,
								fontFamily: 'system-ui, sans-serif',
							}}
						>
							Verified
						</div>
					</div>
					<div style={{textAlign: 'center'}}>
						<div
							style={{
								fontSize: 48,
								fontWeight: 800,
								color: COLORS.blue,
								fontFamily: 'system-ui, sans-serif',
							}}
						>
							&lt;2%
						</div>
						<div
							style={{
								fontSize: 16,
								color: COLORS.black,
								opacity: 0.6,
								fontFamily: 'system-ui, sans-serif',
							}}
						>
							Bounce Rate
						</div>
					</div>
				</div>
			</div>
		</AbsoluteFill>
	);
};

// Scene 6: Coming Soon Finale
const ComingSoonScene: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	const logoScale = spring({fps, frame, config: {damping: 200}});
	const textOpacity = interpolate(frame, [20, 40], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});

	const comingSoonScale = spring({
		fps,
		frame: frame - 40,
		config: {damping: 12, stiffness: 80},
	});

	const ctaOpacity = interpolate(frame, [70, 90], [0, 1], {
		extrapolateLeft: 'clamp',
		extrapolateRight: 'clamp',
	});

	// Pulsing glow effect
	const glowOpacity = 0.3 + Math.sin(frame * 0.1) * 0.15;

	return (
		<AbsoluteFill
			style={{
				background: `linear-gradient(135deg, ${COLORS.black} 0%, #1A1A3E 50%, ${COLORS.darkBlue} 100%)`,
				justifyContent: 'center',
				alignItems: 'center',
			}}
		>
			{/* Animated glow */}
			<div
				style={{
					position: 'absolute',
					width: 600,
					height: 600,
					borderRadius: '50%',
					background: `radial-gradient(circle, ${COLORS.blue}${Math.floor(glowOpacity * 255).toString(16).padStart(2, '0')} 0%, transparent 60%)`,
					transform: `scale(${1 + frame * 0.002})`,
				}}
			/>

			<div
				style={{
					display: 'flex',
					flexDirection: 'column',
					alignItems: 'center',
					gap: 40,
					zIndex: 1,
				}}
			>
				{/* Logo */}
				<div style={{transform: `scale(${logoScale * 2})`}}>
					<div
						style={{
							display: 'flex',
							alignItems: 'center',
							gap: 16,
							fontFamily: 'system-ui, sans-serif',
						}}
					>
						<svg width={60} height={60} viewBox="0 0 40 40" fill="none">
							<path
								d="M20 5L35 15V30L20 40L5 30V15L20 5Z"
								fill={COLORS.blue}
								opacity={0.9}
							/>
							<path
								d="M20 12L28 17V27L20 32L12 27V17L20 12Z"
								fill={COLORS.white}
							/>
							<circle cx="20" cy="22" r="4" fill={COLORS.blue} />
						</svg>
						<span
							style={{
								fontSize: 48,
								fontWeight: 700,
								color: COLORS.white,
							}}
						>
							Intent
							<span style={{color: COLORS.lightBlue}}>Lea</span>
						</span>
					</div>
				</div>

				{/* Coming Soon text */}
				<div
					style={{
						opacity: textOpacity,
						transform: `scale(${Math.max(0.8, comingSoonScale)})`,
						textAlign: 'center',
					}}
				>
					<h1
						style={{
							fontSize: 96,
							fontWeight: 800,
							color: COLORS.white,
							fontFamily: 'system-ui, sans-serif',
							margin: 0,
							letterSpacing: -2,
						}}
					>
						Coming{' '}
						<span
							style={{
								background: `linear-gradient(90deg, ${COLORS.blue}, ${COLORS.lightBlue})`,
								WebkitBackgroundClip: 'text',
								WebkitTextFillColor: 'transparent',
							}}
						>
							Soon
						</span>
					</h1>
				</div>

				{/* Tagline */}
				<p
					style={{
						opacity: ctaOpacity,
						fontSize: 28,
						color: COLORS.white,
						fontFamily: 'system-ui, sans-serif',
						margin: 0,
						textAlign: 'center',
						maxWidth: 700,
						lineHeight: 1.5,
						opacity: ctaOpacity * 0.8,
					}}
				>
					Find buyers before they find your competitors.
					<br />
					<span style={{color: COLORS.lightBlue}}>
						20+ intent signals. Verified leads. Ready to close.
					</span>
				</p>

				{/* CTA Button */}
				<div
					style={{
						opacity: ctaOpacity,
						marginTop: 20,
					}}
				>
					<div
						style={{
							padding: '20px 48px',
							background: COLORS.blue,
							borderRadius: 16,
							boxShadow: `0 0 40px ${COLORS.blue}60`,
						}}
					>
						<span
							style={{
								fontSize: 22,
								fontWeight: 700,
								color: COLORS.white,
								fontFamily: 'system-ui, sans-serif',
							}}
						>
							Join the Waitlist →
						</span>
					</div>
				</div>
			</div>
		</AbsoluteFill>
	);
};

// Main Component
export const IntentLea: React.FC = () => {
	return (
		<AbsoluteFill style={{background: COLORS.white}}>
			{/* Scene 1: Hero - 0 to 120 frames (4 seconds) */}
			<Sequence from={0} durationInFrames={120}>
				<HeroScene />
			</Sequence>

			{/* Scene 2: ICP Input - 120 to 240 frames (4 seconds) */}
			<Sequence from={120} durationInFrames={120}>
				<ICPScene />
			</Sequence>

			{/* Scene 3: Scrapers - 240 to 420 frames (6 seconds) */}
			<Sequence from={240} durationInFrames={180}>
				<ScrapersScene />
			</Sequence>

			{/* Scene 4: Results - 420 to 570 frames (5 seconds) */}
			<Sequence from={420} durationInFrames={150}>
				<ResultsScene />
			</Sequence>

			{/* Scene 5: Verification - 570 to 720 frames (5 seconds) */}
			<Sequence from={570} durationInFrames={150}>
				<VerificationScene />
			</Sequence>

			{/* Scene 6: Coming Soon - 720 to 900 frames (6 seconds) */}
			<Sequence from={720} durationInFrames={180}>
				<ComingSoonScene />
			</Sequence>
		</AbsoluteFill>
	);
};
