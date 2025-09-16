#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Calculos
# Ubicación:		Ope
# Descripción: 		Calcula precios por Servicios
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Ope::Calculos;
use strict;
use Ope::Config;
use Ope::Operacion;
use Ope::Articulo;
use Ope::ReglaComercial;
use Ope::Puerto;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	$object->setProperty( 'errores',	 	0);
	$object->setProperty( 'txt_errores',	'');

	$object->setProperty( 'traces',	'');

	return $object;
}

sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;

	return $object->{$campo};
}

sub Calcular {
	my $object = shift;
	
	#$Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm --> id_sucursal --> ' . $object->getProperty('id_sucursal')  	. "<br>");
	$Std::Config::debugging_digikol->ShowOnDebug('<br>Calculos.pm --> ITEM --> ' 	. $object->getProperty('desc_item')  		. "<br>");
	
	my $obj_articulo = Ope::Articulo->new($object->getProperty('CONEXION'), $object->getProperty('id_sucursal'), $object->getProperty('id_item'));
	
	$object->setProperty('forma_calculo',$obj_articulo->getProperty('forma_calculo'));
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm  sucursal --> ' . $object->getProperty('id_sucursal')  . "<br>");
	$Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm  puerto   --> ' . $object->getProperty('id_puerto')  . "<br>");
	$Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm  id_item  --> ' . $object->getProperty('id_item')  . "<br>");
	$Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm  formula de calculo  --> ' . $object->getProperty('forma_calculo')  . "<br>");
	$Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm  tipo_carga  --> ' . $object->getProperty('tipo_carga')  . "<br>");
	
	#### Analizo acuerdo comercial #####
	my $reglaaux = Ope::ReglaComercial->new($object->getProperty('CONEXION'));
	$reglaaux->setProperty('id_sucursal'	, $object->getProperty('id_sucursal'));
	$reglaaux->setProperty('id_item'		, $object->getProperty('id_item'));
	$reglaaux->setProperty('id_puerto'		, $object->getProperty('id_puerto'));
	
	$Std::Config::debugging_digikol->ShowOnDebug('Me fijo si hay acuerdo con el cliente  --> : ' . $object->getProperty('id_cliente') . '<br>');
	my $txt_errores = $reglaaux->getValorAcuerdoComercial( $object->getProperty('id_cliente'));

	
	
	if ( $obj_articulo->getProperty('tipo_carga'))
	{

		if ( $obj_articulo->getProperty('tipo_carga') ne $object->getProperty('tipo_carga'))
		{
			$object->setTrace('El ítem no se calcula para el tipo de carga de esta operacion.');
			$Std::Config::debugging_digikol->ShowOnDebug(' El ítem no se calcula para el tipo de carga de esta operacion. <br>');
			return;
		
		}

	}
	

	if ($object->getProperty('forma_calculo') eq "ST")
		{
		 #Calculo en forma estándar (precio x cantidad)
		 $Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm --> Voy x ST <br>');
		 $object->CalcularEstandar( $reglaaux);
		}
	elsif ($object->getProperty('forma_calculo') eq "FO")
		{
		 #Calculo x fórmula configurable
		 $object->CalcularxFormula( $reglaaux);
		}
	elsif ($object->getProperty('forma_calculo') eq "SI")
		{
		 #Calculo x Sistema
		 $object->CalcularxSistema( $reglaaux);
		}
	else
		{
			$object->setError('La forma de cálculo para el ítem es inválida.');
			$Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm --> errores ... ' . $object->getProperty('txt_errores')  . "<br>");
			return;
		}

	return;
}

sub CalcularEstandar {
	my $object 		= shift;
	my $reglaaux 	= shift;

	my $formula 	 = $object->getProperty('formula');
	my $resultado	 = 0.00;
	my $neto	 	 = 0.00;
	my $regla		 = $reglaaux->getProperty('id_regla');
	## my $precio_unitario = $object->getProperty('precio_unitario');
	
	my $puertoaux = Ope::Puerto->new( $object->getProperty('CONEXION'), $object->getProperty('id_puerto'));
	my $cant		 = $object->getProperty('cant_a_calcular');
	
	
	if ($object->getProperty('id_puerto') eq  $Ope::Config::puertos->{'SAN_NICOLAS'})
	{
		if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_CENTRAL_TERMICA'})
		{
			if ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'LANCHAS'})
			{
				$cant		= 1;
			}

			if($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'HOLDS_INSPECTION'})
			{
				$resultado  = 0;
				$neto		= 0;
				$cant		= 0;
			}
			if($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'TANKS_INSPECTION'})
			{
				$resultado  = 0;
				$neto       = 0;
				$cant       = 0;
			}
		}
	}						
 
	##Agrego nueva palmira
	if ($object->getProperty('id_puerto') eq  $Ope::Config::puertos->{'NUEVA_PALMIRA'})
	{
		##Si el puerto es nueval palmira, tiene que tener vessels clearence, asi que le cambio la cantidad a uno (por defecto es cero)
		if ($object->getProperty('id_item') == $Ope::Config::items_especiales->{'VESSEL_CLEARENCE'})
		{	
			$cant = 1;
		}
	
		##No tiene que haber lanchas para las terminales ANP, OUNTUR y Navios mineral
		if ($object->getProperty('id_item') == $Ope::Config::items_especiales->{'LANCHAS'})
		{		
		
			if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ANP'} ||
			$object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ONTUR'} ||
			$object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_NAVIOS_MINERAL'})
			{
				$cant		= 0;
			}elsif ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_TGU'} ||
			$object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_NAVIOS_GRANOS'})
			{
				$cant		= 1;
			}
		}

		## No tiene gastos de custom house excepto para navios mineral
		if ($object->getProperty('id_item') == $Ope::Config::items_especiales->{'CUSTOM_HOUSE'})
		{
			if ($object->getProperty('id_terminal') != $Ope::Config::terminales->{'URNVP_NAVIOS_MINERAL'}){
			$cant		= 0;
			}
		}
		
		if ($object->getProperty('id_item') == $Ope::Config::items_especiales->{'HOLDS_INSPECTION'})
		{
			##No hay holds inspection ANP, OUNTUR y Navios mineral

			if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ANP'} ||
			$object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ONTUR'} ||
			$object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_NAVIOS_MINERAL'})
			{
				$cant		= 0;
			}
		
		}	
	}
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Calculo Tarifa Estandar --> Cant: ' . 
							$object->getProperty('cant_a_calcular') . '  x Precio: ' . $object->getProperty('precio_unitario') . "<br>");

	$resultado 	= $cant * $object->getProperty('precio_unitario');
	$neto		= $resultado;
	$Std::Config::debugging_digikol->ShowOnDebug('Resultado --> ' . $resultado . "<br>");
	
	$Std::Config::debugging_digikol->ShowOnDebug('Regla comercial: ' . $regla . "<br>");	

	
	if ( $regla ne 0 )
	{
	
		
		if ($reglaaux->getProperty('valor1') )
		{
			if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
			{
				$neto 			= $reglaaux->getProperty('valor1');
				if ( $object->getProperty('id_item') eq $Ope::Config::items_especiales->{'FIXEDLUMPSUM'} )
				{
					$object->setProperty('precio_unitario', $neto);
				}
			}	
			elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
			{
				$neto 			= $neto - ($neto * $reglaaux->getProperty('valor1')/100);
			}
		} 
		else {
			$regla = 0;
			if ( $object->getProperty('id_item') eq $Ope::Config::items_especiales->{'FIXEDLUMPSUM'} )
			{
				$resultado  = 0;
				$neto		= 0;
				$cant		= 0;
			}
		}	
				
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Puerto: ' .  $puertoaux->getProperty('costa') . "<br>");
	if ( $puertoaux->getProperty('costa') eq 'MAR' &&  $object->getProperty('id_item') eq $Ope::Config::items_especiales->{'FIXEDLUMPSUM'})
	{
				$resultado  = 0;
				$neto		= 0;
				$cant		= 0;
	}
	
	
		
	### Particularidad de San Nicolas
	
	if ($object->getProperty('id_puerto') eq  $Ope::Config::puertos->{'SAN_NICOLAS'})
	{
		if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_SIDERAR'})
		{

			if ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'LANCHAS'}){

			$resultado  = 0;
			$neto		= 0;
			$cant		= 0;

			}
			if($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'HOLDS_INSPECTION'}){

				$resultado  = 0;
				$neto		= 0;
				$cant		= 0;
			}
			if($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'TANKS_INSPECTION'})
			{
				$resultado  = 0;
				$neto       = 0;
				$cant       = 0;
			}

			if ( ( $object->getProperty('id_item') eq $Ope::Config::items_especiales->{'GAS_FREE'})  &&
			 ($object->getProperty('tipo_carga') eq 'L') )
				{
			$resultado  = 0;
			$neto		= 0;
			$cant		= 0;
				}
			if ( ( $object->getProperty('id_item') eq $Ope::Config::items_especiales->{'OSRO_ANNEX'})  &&
			 ($object->getProperty('tipo_carga') eq 'L') )
			{
				$resultado  = 0;
				$neto		= 0;
				$cant		= 0;
			}
	
			

		}

		if ( ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'LANCHAS'}) &&
			 ($object->getProperty('tipo_carga') eq 'F')
			) 
										
		{
			$resultado  = 0;
			$neto		= 0;
			$cant		= 0;
		}
	}	

	### Particularidad de Puertos de Mar
	
	if ($object->getProperty('id_puerto') eq  $Ope::Config::puertos->{'BAHIA_BLANCA'} || 
		$object->getProperty('id_puerto') eq  $Ope::Config::puertos->{'NECOCHEA'})
	{
		if ( ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'TANKS_INSPECTION'}) &&
			 ($object->getProperty('tipo_carga') eq 'L')
			) 
										
		{
			$resultado  = 0;
			$neto		= 0;
			$cant		= 0;
		}
	}	

	$Std::Config::debugging_digikol->ShowOnDebug('Neto ' . $neto . "<br>");	
	$Std::Config::debugging_digikol->ShowOnDebug('Cant ' . $cant . "<br>");	
	$Std::Config::debugging_digikol->ShowOnDebug('id_regla ' . $regla . "<br>");
	$Std::Config::debugging_digikol->ShowOnDebug('resultado' . $resultado . "<br");	
	
	$object->setProperty('precio_total', 		$neto);
	$object->setProperty('precio_bruto_total', 	$resultado);
	$object->setProperty('descuento_ac', 		$resultado - $neto);
	$object->setProperty('cant',				$cant);
	$object->setProperty('id_regla',		$regla);

	return;
}

sub CalcularxFormula {
	my $object 		= shift;
	my $reglaaux 	= shift;

	my $formula 		= $object->getProperty('formula');
	my $resultado		= 0.00;
	my $neto			= 0.00;
	my $regla			= $reglaaux->getProperty('id_regla');
	### my $descuento_ac 	= 0.00;

	if ($formula eq "")
		{
			$object->setError('No hay fórmula cargada para el ítem.');
			return;
		}

	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
		
	
	# Se agregan variables intermedias porque sino no se reemplazan en el eval.
	my $v_cant_a_calcular 	= $object->getProperty('cant_a_calcular');	
	if ( $object->getProperty('id_item') eq $Ope::Config::items_especiales->{'ANCHORAGE'})
	{
		if ( $object->getProperty('fondeo'))
			{ $v_cant_a_calcular =  $object->getProperty('fondeo');}
	}	
	my $v_cf 				= $buque->getProperty('coeficiente_fiscal');
	my $v_eslora 			= $buque->getProperty('eslora');
	my $v_tonel 			= $buque->getProperty('tonel');
	my $precio 				= $object->getProperty('precio_unitario');
	my $v_fondeo_rpl		= $object->getParametroPrecio('FISCAL_FONDEO_RIODELAPLATA');	

	$Std::Config::debugging_digikol->ShowOnDebug('Tonel del buque : ' . $v_tonel );
	### Reemplazo variables del Buque
	$formula =~ s/\[COEFICIENTE_FISCAL\]/$v_cf/gi;
	$formula =~ s/\[ESLORA\]/$v_eslora/gi;
	$formula =~ s/\[TONEL\]/$v_tonel/gi;
	$formula =~ s/\[UNIDADES\]/$v_cant_a_calcular/gi;
	$formula =~ s/\[PRECIO_UNITARIO\]/$precio/gi;
	$formula =~ s/\[FONDEO_RPL\]/$v_fondeo_rpl/gi;

	if (!$object->getProperty('dias'))
		{

			if ($object->getProperty('obj_fecha_desde') && $object->getProperty('obj_fecha_hasta'))
				{
				  my $fecha_hasta = $object->getProperty('obj_fecha_hasta');
				  my $fecha_desde = $object->getProperty('obj_fecha_desde');

				  $object->setProperty('dias',$fecha_hasta->restofecha($fecha_desde) + 1);
				}
			else
				{
				  $object->setProperty('dias',1);
				}
		}
    my $v_dias 		= $object->getProperty('dias');
	if (( $object->getProperty('id_item') eq $Ope::Config::items_especiales->{'OIL_SPILL_PROTECTION'}) )
	{
	
		$Std::Config::debugging_digikol->ShowOnDebug('PUERTO con OIL SPILL PROTECTION --> '	 . $object->getProperty('id_puerto') . "<br>");
		$Std::Config::debugging_digikol->ShowOnDebug('TERMINAL  con OIL SPILL PROTECTION --> ' . $object->getProperty('id_terminal') . "<br>");
		$Std::Config::debugging_digikol->ShowOnDebug('CARGA  con OIL SPILL PROTECTION  --> '	 . $object->getProperty('tipo_carga')  . "<br>");	
	
		if ( ($object->getProperty('id_puerto') 	eq  $Ope::Config::puertos->{'ROSARIO'}) && 	
			 ($object->getProperty('id_terminal') 	== $Ope::Config::terminales->{'ARROS_TPR'}) && 
			 ($object->getProperty('tipo_carga') 	eq 'L') 
			)
			{ 	$v_dias		= 1;
				$v_cant_a_calcular = 1;
				$regla		= 0;
			}
		elsif( 	($object->getProperty('id_puerto') 		eq  $Ope::Config::puertos->{'SAN_LORENZO'}) 			&& 	
				($object->getProperty('id_terminal') 	==  $Ope::Config::terminales->{'ARSLO_VICENTIN'} ) 	&&
				($object->getProperty('tipo_carga') 	eq  'L') 
			)
			{ 	
				$Std::Config::debugging_digikol->ShowOnDebug("ENTRE!!!!!<br>");
				$v_dias		= $object->getProperty('dias');
				$v_cant_a_calcular = 1;
				$regla		= 0;
			}
		else 
			{ $v_dias = 0;
			$v_cant_a_calcular = 0;}	
	}																									 
    $formula =~ s/\[DIAS\]/$v_dias/gi;
	$formula = ' $resultado = ' . $formula;
	$Std::Config::debugging_digikol->ShowOnDebug("Calculo formula :" . $formula . " <br>");

	eval $formula;
	
	
	$neto = $resultado;

	if ( $regla ne 0 )
	{
		if ($reglaaux->getProperty('valor1') )
		{
			if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
			{
				$neto 			= $reglaaux->getProperty('valor1');
		
			}
			elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
			{
				$neto 			= $resultado - ($resultado * $reglaaux->getProperty('valor1')/100);
			}
		} else {
			$regla = 0;
		}	
				
	}
	### Pregunto lo del grupo de puertos.
	my $obj_puerto = Ope::Puerto->new($object->{'CONEXION'}, $object->getProperty('id_puerto'));
	
	if ( $object->getProperty('id_item') eq $Ope::Config::items_especiales->{'ANCHORAGE'} &&  $object->getProperty('fondeo'))
			{ $object->setProperty('precio_unitario', 		$neto);}
	
		

	$object->setProperty('cant',				$v_cant_a_calcular);
	$object->setProperty('precio_total', 		$neto);
	$object->setProperty('descuento_ac', 		$resultado - $neto);
	$object->setProperty('precio_bruto_total', 	$resultado);
	$object->setProperty('id_regla', 	$regla);
	$Std::Config::debugging_digikol->ShowOnDebug('Precio Total : ' . $neto );
	

	return;
}


sub CalcularxSistema {
	my $object 		= shift;
	my $reglaaux 	= shift;

	my $importe=0;

	$Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm  CalcularxSistema  --> ' . $Ope::Config::items_especiales->{'MOORING'}  . "<br>");
	#===========================================
	# Traigo Prestador del Item
	#===========================================
	if ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'HIDROVIA'})
		{$object->CalculoTollDues( $reglaaux);}
	elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'RIOVIA'})
		{$object->CalculoRiovia($reglaaux);}
	elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_RIO_DE_LA_PLATA'})
		{$importe=$object->CalculoPilotajeRiodelaPlata($reglaaux);}
	elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_RIO_PARANA'})
		{$importe=$object->CalculoPilotajeParana($reglaaux);}
	elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_URU'})
		{$importe=$object->CalculoPilotajeUru($reglaaux);}													
	elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'PILOTAJE_PUERTO'})
		{$importe=$object->CalculoPilotajePuerto($reglaaux);}
	elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'TAX_ON_D/C'})
		{$importe=$object->CalculoTaxOnDC($reglaaux);}
	#elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'INMIGRATION_EXPENSES'})
	#	{$importe=$object->CalculoInmigrationExpenses();}
	elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'LIGHTDUES'})
		{$importe=$object->CalculoLightDues($reglaaux);}
	elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'PORTDUES'})
		{$importe=$object->CalculoPortDues($reglaaux);}
	elsif ($object->getProperty('id_item') eq $Ope::Config::items_especiales->{'MOORING'})
		{$importe=$object->CalculoMooringUnmooring($reglaaux);}
	elsif (	$object->getProperty('id_item') eq $Ope::Config::items_especiales->{'TOWAGE_UPRIVER'})
		{$importe=$object->CalculoTowages($reglaaux);}
	elsif (	$object->getProperty('id_item') eq $Ope::Config::items_especiales->{'SHORE_GANGWAY'})
		{$importe=$object->CalculoShoreGangway($reglaaux);}	
	elsif (	$object->getProperty('id_item') eq $Ope::Config::items_especiales->{'HEADCLERK'})
		{$importe=$object->CalculoHeadClerk($reglaaux);}	
	elsif (	$object->getProperty('id_item') eq $Ope::Config::items_especiales->{'WATCHMEN'})
		{$importe=$object->CalculoWatchmen($reglaaux);}	
	elsif (	$object->getProperty('id_item') eq $Ope::Config::items_especiales->{'AGENCY_FEE'})
		{$importe=$object->CalculoAgencyFee($reglaaux);}	
		
	else
		{
			$object->setError('No hay algoritmo sistematizado para el cálculo del Item.:');
			return;
		}



	return 1;
}

sub CalculoTaxOnDC{
	my $object 	= shift;
	my $reglaaux = shift;
	
	
	my $tarifa_neta 	= 0.00;
	my $tarifa_bruta	= 0.00;
	my $errors			= "";
	my $regla 			= $reglaaux->getProperty('id_regla');

	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
	
	if (!$object->getProperty('id_puerto'))
		{
			$object->setError('No se seteó el puerto');
			return;
		}

	($regla, $tarifa_bruta, $tarifa_neta, $errors) 	=  $object->calcularTax($reglaaux, $object->getProperty('parada') );	
		
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
	$Std::Config::debugging_digikol->ShowOnDebug('<br>' . $object->getProperty('traces') . "<br>");
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');
	
	if ( $errors ) 
	{
		$tarifa_neta = $tarifa_bruta = 0;
	}	
	$object->setProperty('precio_total',	$tarifa_neta);
	$object->setProperty('cant',			1);
	$object->setProperty('precio_unitario',	$tarifa_neta);
	$object->setProperty('descuento_ac',	$tarifa_bruta - $tarifa_neta);
	$object->setProperty('precio_bruto_total',	$tarifa_bruta);
	$object->setProperty('id_regla',	$regla);
	
	#### Recalculo el item para otras paradas si las hubiese. 
	my $txtconsulta  = " SELECT * ";
	$txtconsulta 	.= "  FROM isa_operaciones_items ";
	$txtconsulta 	.= " WHERE id_operacion	= " . $object->getProperty('id_operacion');
	$txtconsulta 	.= "   AND id_item 		= " . $object->getProperty('id_item');
	$txtconsulta 	.= "   AND id_sucursal	= " . $object->getProperty('id_sucursal');
	$txtconsulta 	.= "   AND parada		<> ". $object->getProperty('parada');
	$Std::Config::debugging_digikol->ShowOnDebug('Busco mismo item cargado anteriormente para este puerto: ' . $txtconsulta . ' <br>');
	my $querypuertos= Std::Query->new($object->{'CONEXION'});
	$querypuertos->querymultiple($txtconsulta);
	my $arreglopuertos	= $querypuertos->getfilas();
	my $cantpuertos   	= $querypuertos->getcantfilas();

	my $tarifa_pp_neta = 0.00;
	my $tarifa_pp_bruta = 0.00;
	my $errors_pp = "";
	for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	{
		($regla, $tarifa_pp_bruta, $tarifa_pp_neta, $errors_pp) 	=  
						$object->calcularTax($reglaaux, $arreglopuertos->[$x_puertos]{'parada'} , 'recalcular');	
						
		my $descuento = $tarifa_pp_bruta - $tarifa_pp_neta;				
	
		my $txtconsulta  = " UPDATE isa_operaciones_items ";
		$txtconsulta.= "   SET precio_unitario_cotiz 	 	 = ". $tarifa_pp_neta
								. " ,precio_total_cotiz		 = " . $tarifa_pp_neta
								. " ,precio_unitario_real	 = " . $tarifa_pp_neta
								. " ,precio_total_real 		 = "	. $tarifa_pp_neta
								. " ,precio_bruto_total		 = " . $tarifa_pp_bruta 
								. " ,descuento_ac		 	=  " 		. $descuento 
								. " ,id_regla		 		=  " 	. $regla. " " ;
		$txtconsulta.= "  WHERE id_operacion 	= " . $object->getProperty('id_operacion');
		$txtconsulta.= "    AND id_item 		= " . $arreglopuertos->[$x_puertos]{'id_item'};
		$txtconsulta.= "    AND parada 		= " . $arreglopuertos->[$x_puertos]{'parada'};
		
		$Std::Config::debugging_digikol->ShowOnDebug('Actualizo el item TAX_ON_D/C : ' . $txtconsulta . ' <br>');
		my $query		= Std::Query->new($object->{'CONEXION'});
		$query->ejecuta($txtconsulta);	
	 	
	}
	
	
}

sub calcularTax { 

	my $object		= shift;
	my $reglaaux	= shift;
	my $parada		= shift;
	my $tipo		= shift;
	
	
	my $regla 			= $reglaaux->getProperty('id_regla');
	my $errors			= "";
	my $tarifa_neta 	= 0.00;
	my $tarifa_bruta 	= 0.00;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Calculos.pm -->CalcularTax  --> $tipo : ' . $tipo . ' <br>');
	## Debo agregar el item en esta parada, pero primero me fijo que no se haya cargado en uno anterior.
	my $txtconsulta  = " SELECT * ";
	$txtconsulta 	.= "  FROM isa_operaciones_items ";
	$txtconsulta 	.= " WHERE id_operacion	= " . $object->getProperty('id_operacion');
	$txtconsulta 	.= "   AND id_item 		= " . $object->getProperty('id_item');
	$txtconsulta 	.= "   AND id_sucursal	= " . $object->getProperty('id_sucursal');
	$txtconsulta 	.= "   AND parada		= " . $parada;
	$Std::Config::debugging_digikol->ShowOnDebug('Busco mismo item cargado anteriormente para este puerto: ' . $txtconsulta . ' <br>');
	my $query		= Std::Query->new($object->{'CONEXION'});
	my $lin_rec       = $query->queryrecord($txtconsulta);
										
	##$Std::Config::debugging_digikol->ShowOnDebug('Existe items ??  : ' . $lin_rec->{'id_item'} . ' <br>');
	if ( ($lin_rec->{'id_item'}) && (!$tipo))
	{
		$txtconsulta  = " DELETE ";
		$txtconsulta .= "   FROM isa_operaciones_items ";
		$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
		$txtconsulta .= "    AND id_item 		= " . $object->getProperty('id_item');
		$txtconsulta .= "    AND id_sucursal	= " . $object->getProperty('id_sucursal');
		$txtconsulta .= "    AND parada			= " . $parada;
	    $Std::Config::debugging_digikol->ShowOnDebug('Borro item anterior para la parada  : ' . $txtconsulta . ' <br>');
		$query->ejecuta($txtconsulta);
										
	}
	
	## Sumo los costos netos y brutos de la parada.
	my $txtconsulta  = " SELECT sum(precio_total_cotiz) total_cotiz_puerto, sum(precio_bruto_total) total_bruto_puerto ";
	$txtconsulta 	.= "  FROM isa_operaciones_items ";
	$txtconsulta 	.= " WHERE id_operacion	= " . $object->getProperty('id_operacion');
	$txtconsulta 	.= "   AND parada		= " . $parada;
	$txtconsulta 	.= "   AND id_item		<>  " . $Ope::Config::items_especiales->{'AGENCY_FEE'};
	if ( $tipo ) 
	{
		$txtconsulta 	.= "   AND id_item		<> '6265'";
	}	
	$Std::Config::debugging_digikol->ShowOnDebug('Sumo costos de puerto: ' . $txtconsulta . ' <br>');
	my $sumcostos_rec       = $query->queryrecord($txtconsulta);
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sumo costos de puerto netos : ' . $sumcostos_rec->{'total_cotiz_puerto'} . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('Sumo costos de puerto brutos : ' . $sumcostos_rec->{'total_bruto_puerto'} . ' <br>');
	if ( $sumcostos_rec->{'total_cotiz_puerto'} || $sumcostos_rec->{'total_bruto_puerto'} )
	{
		my $value;
		
		if ($reglaaux->getProperty('formula_calculo') eq 'PORC' and ($reglaaux->getProperty('valor1') ne "")){
			$value = 0.01 * $reglaaux->getProperty('valor1');
		} else {
			$value = 0.012;		
		}
			
		

			if (  $sumcostos_rec->{'total_cotiz_puerto'})
			{  
				$object->setTrace("Tarifa Tax ON D/C NETO  --> " . $sumcostos_rec->{'total_cotiz_puerto'}  . " * ".$value." ");
				$tarifa_neta = $sumcostos_rec->{'total_cotiz_puerto'} * $value;
			} 
 
			if (  $sumcostos_rec->{'total_bruto_puerto'})
			{
				$object->setTrace("Tarifa Tax ON D/C  BRUTA --> " . $sumcostos_rec->{'total_bruto_puerto'}  . " * 0.012");
				$tarifa_bruta = $sumcostos_rec->{'total_bruto_puerto'} * $value;
			}
			
										
	}else
	{
			
			$object->setError('No hay items para el puerto. No se calcula el tax.');
			$errors = "No hay items para el puerto!!!.";
			
	}
	
	if ( $regla ne 0 )
	{
		if ($reglaaux->getProperty('valor1') )
		{
			if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
			{
				$tarifa_neta = $reglaaux->getProperty('valor1');
		
			}
		} else {
			$regla = 0;
		}	
				
	}
	
	
	return ($regla, $tarifa_bruta, $tarifa_neta, $errors);	
}	
sub CalculoRiovia{
	my $object 			= shift;
	my $reglaaux		= shift;

	my $escalas;
	my $cantescalas=0;

	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
	
	if (!$object->getProperty('id_operacion'))
		{
			#### Verifico si entra por cálculo manual de sección individual

			if (!$object->getProperty('seccion_desde'))
				{
					$object->setError('No se recibió el Número de la Operacion o los datos de las secciones.');
					return;
				}
			else
				{
				 $cantescalas++;
	 			 if ($object->getProperty('costa_desde') eq "MAR")
				 	{$escalas->[$cantescalas]{'seccion'}="0.0";}
				 else
				 	{$escalas->[$cantescalas]{'seccion'}=$object->getProperty('seccion_desde');}
				}

			if (!$object->getProperty('seccion_hasta'))
				{
					$object->setError('No se recibió el Número de la Operacion o los datos de las secciones.');
					return;
				}
			else
				{
				 $cantescalas++;
	 			 if ($object->getProperty('costa_hasta') eq "MAR")
				 	{$escalas->[$cantescalas]{'seccion'}="0.0";}
				 else
				 	{$escalas->[$cantescalas]{'seccion'}=$object->getProperty('seccion_hasta');}
				}
		}
	else
		{
			my $operacion	= Ope::Operacion->new($object->getProperty('CONEXION'),$object->getProperty('id_operacion'));

			#
			# Obtengo datos de las secciones que atraviesa la operación
			#

			# Si la operación inicia en recalada comienza de la sección 0.0
			if ($operacion->getProperty('inicio') eq "R")
				{
				 $cantescalas++;
				 $escalas->[$cantescalas]{'seccion'}="0.0";
				}

			# Si la operación inicia en zona común comienza de la sección 1.1
			if ($operacion->getProperty('inicio') eq "Z")
				{
				 $cantescalas++;
				 $escalas->[$cantescalas]{'seccion'}="1.1";
				}

			#
			# Recorro cada una de las paradas de la operación
			#
			my $queryst="";
			$queryst.=" SELECT ";
			$queryst.=" 	isa_puertos.id_puerto, ";
			$queryst.=" 	isa_puertos.toll_section, ";
			$queryst.=" 	isa_puertos.costa, ";
			$queryst.=" 	isa_operaciones_puertos.arrival_draft, ";
			$queryst.=" 	isa_operaciones_puertos.sailing_draft, ";
			$queryst.=" 	isa_operaciones_puertos.parada ";
			$queryst.=" FROM isa_operaciones_puertos, isa_puertos ";
			$queryst.=" WHERE isa_operaciones_puertos.id_puerto	= isa_puertos.id_puerto ";
			$queryst.="  AND id_operacion = " . $object->getProperty('id_operacion');
			$queryst.="  AND id_estado			= 'OK' ";
			$queryst.="  ORDER BY fecha_entrada_programada; ";

			my $querypuertos= Std::Query->new($object->{'CONEXION'});
			$querypuertos->querymultiple($queryst);
			my $arreglopuertos	= $querypuertos->getfilas();
			my $cantpuertos   	= $querypuertos->getcantfilas();

			my $calado_final="";
		    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
			 {
			 	my $costa			=$arreglopuertos->[$x_puertos]{'costa'};
			 	my $seccion			=$arreglopuertos->[$x_puertos]{'toll_section'};

				# Si es puerto de mar => Sale del río por sección 0.0
				if ($costa eq "MAR")
					{$seccion = "0.0";}

			 	$cantescalas++;
				$escalas->[$cantescalas]{'seccion'}=$seccion;
				$escalas->[$cantescalas]{'calado'} = $arreglopuertos->[$x_puertos]{'arrival_draft'}; # Ver si hace falta convertir unidad

				$calado_final		=$arreglopuertos->[$x_puertos]{'sailing_draft'};
			 }

			# Si la operación finaliza en recalada termina en la sección 0.0
			if ($operacion->getProperty('fin') eq "R")
				{
					 # Guardo el Calado de Salida del Ultimo puerto

					$cantescalas++;
					$escalas->[$cantescalas]{'seccion'}="0.0";
					$escalas->[$cantescalas]{'calado'} =$calado_final;
				}

			# Si la operación finaliza en zona común termina en la sección 1.1
			if ($operacion->getProperty('fin') eq "Z")
				{
					 # Guardo el Calado de Salida del Ultimo puerto

					$cantescalas++;
					$escalas->[$cantescalas]{'seccion'}="1.1";
					$escalas->[$cantescalas]{'calado'} =$calado_final;
				}
		}

	my $tarifa = 0;
	my $calado	= $buque->getProperty('calado');
	$object->setTrace('Calado Buque: ' . $calado);
	$object->setTrace('TRN Buque: ' . $buque->getProperty('tonel'));

	$Std::Config::debugging_digikol->ShowOnDebug('Calculo Riovia escalas: ' . $cantescalas . "<br>");

	# Recorro y analizo desde el 2do. tramo y calculo toll contra el tramo anterior
	for (my $x_escala=2; $x_escala<=$cantescalas; $x_escala++)
		{
			my $btpercent = 0;
			my $dtpercent = 0;

			my $seccion_hasta=$escalas->[$x_escala]{'seccion'};
			my $seccion_desde=$escalas->[$x_escala-1]{'seccion'};

			$Std::Config::debugging_digikol->ShowOnDebug('Calculo Riovia secciones: ' . $seccion_desde . " - " . $seccion_hasta ."<br>");
			$object->setTrace("\nAnalizo tramo: " . $seccion_desde . " - " . $seccion_hasta);

			# No utilice el Draft real, sino el calado máximo del buque
			#my $calado	= $escalas->[$x_escala]{'calado'};
			my $cdd;

			if (
					(
						($seccion_desde eq "0.0") ||
						($seccion_desde eq "1.1")
					)
				&& 	(
						($seccion_hasta eq "1.2") ||
						($seccion_hasta eq "1.3") ||
						($seccion_hasta eq "2.0") ||
						($seccion_hasta eq "2.1") ||
						($seccion_hasta eq "3.0")
					)
				)
				   {
				   	#Cruzo Riovia Upstream
					$object->setTrace('Cruzo ríovía upstream');
				   	$tarifa += $object->getTarifaRiovia($calado,$buque->getProperty('tonel'));
				   }
			elsif (
					(
						($seccion_desde eq "1.2") ||
						($seccion_desde eq "1.3") ||
						($seccion_desde eq "2.0") ||
						($seccion_desde eq "2.1") ||
						($seccion_desde eq "3.0")
					)
				&& 	(
						($seccion_hasta eq "0.0") ||
						($seccion_hasta eq "1.1")
					)
				 )
				   {
				   	#Cruzo Riovia Downstream
					$object->setTrace('Cruzo ríovía downstream');
				   	$tarifa += $object->getTarifaRiovia($calado,$buque->getProperty('tonel'));
				   }
			else
					{
					 	$object->setTrace('No cruzo ríovía!');
				   		$tarifa += 0;
					}

			$Std::Config::debugging_digikol->ShowOnDebug('Calculo Tarifa Riovia: Desde' . $seccion_desde . ' Hasta ' . $seccion_hasta . " = " . $tarifa . "<br>");
		}

	$object->setTrace('Total General: ' . $tarifa);


	$object->setProperty('cant',			1);
	$object->setProperty('precio_unitario',	$tarifa);
	$object->setProperty('precio_total', 	$tarifa);
	$object->setProperty('descuento_ac', 	0);
	$object->setProperty('precio_bruto_total', 	$tarifa);
	$object->setProperty('id_regla', $reglaaux->getProperty('id_regla'));
}

sub CalculoTollDues{
	my $object 			= shift;
	my $reglaaux		= shift;

	my $escalas;
	my $cantescalas	=0;
	my $regla		= $reglaaux->getProperty('id_regla');

	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	my $lin_rec;
	my $operacion					= "";
	my $descontar_primer_puerto 	= 0;
	my $tarifa_seccion_extra		= 0;
	my $dif = 0;
	my $seccion_siguiente			= "0.0";
	my $trace = '';			
	
	if ( !$buque->getProperty('id_buque') )
	{
			##$Std::Config::debugging_digikol->ShowOnDebug('BUQUE - OPERACION  --> : ' .  $object->getProperty('id_operacion') . '<br>');
			$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));
	}
		
	if (!$object->getProperty('id_operacion'))
	{
			#### Verifico si entra por cálculo manual de sección individual
			$cantescalas++;
			if (!$object->getProperty('seccion_desde'))
			{
					$object->setError('No se recibió el Número de la Operacion o los datos de las secciones.');
					return;
			}
			else
			{
				 if ($object->getProperty('costa') eq "MAR")
				 {
					$escalas->[$cantescalas]{'seccion_desde'}	= "0.0";
					#$escalas->[$cantescalas]{'costa_desde'}		= $object->getProperty('costa_desde');
					#$escalas->[$cantescalas]{'id_puerto_desde'}	= $object->getProperty('puerto_desde');
				 }
				 else
				 {	
					$escalas->[$cantescalas]{'seccion_desde'}	= $object->getProperty('seccion_desde');
					#$escalas->[$cantescalas]{'costa_desde'}		= $object->getProperty('costa_desde');
					#$escalas->[$cantescalas]{'id_puerto_desde'}	= $object->getProperty('puerto_desde');}
				 }	
			}

			if (!$object->getProperty('seccion_hasta'))
				{
					$object->setError('No se recibió el Número de la Operacion o los datos de las secciones.');
					return;
				}
			else
				{
				 
	 			 if ($object->getProperty('costa_hasta') eq "MAR")
				 {
					$escalas->[$cantescalas]{'seccion_hasta'}	= "0.0";
					#$escalas->[$cantescalas]{'costa_hasta'}		= $object->getProperty('costa_hasta');
					#$escalas->[$cantescalas]{'id_puerto_hasta'}	= $object->getProperty('puerto_hasta');}
				 }	
				 else
				 {
					$escalas->[$cantescalas]{'seccion_hasta'}	= $object->getProperty('seccion_hasta');
					#$escalas->[$cantescalas]{'costa_hasta'}		= $object->getProperty('costa_hasta');
					#$escalas->[$cantescalas]{'id_puerto_hasta'}	= $object->getProperty('puerto_hasta');
				 }
			}
				
			$escalas->[$cantescalas]{'tn_carga'}		=$object->getProperty('tn_carga');	
			$escalas->[$cantescalas]{'calado_entrada'}	=$object->getProperty('arrival_draft');	
			$escalas->[$cantescalas]{'calado_salida'}	=$object->getProperty('sailing_draft');	
				
	}
	else
	{
			## *-----------------------------------------------------------------------------------------------------
			##  EXISTE OPERACION 
			## *-----------------------------------------------------------------------------------------------------
			
			$operacion	= Ope::Operacion->new($object->getProperty('CONEXION'),$object->getProperty('id_operacion'));
			$cantescalas++;
			###my $parada_anterior = $object->getProperty('parada') - 1;
			### ME FIJO SI YA SE CALCULO EL TOLL DUES Y SACO LAS PARADAS YA CALCULADAS QUE SEAN SOBRE EL PARANA
			## Me fijo que ya no tenga cargado otro de los items especificados
			my  $txtconsulta  = " SELECT ioi.parada, iop.id_puerto, ip.toll_section, iop.sailing_draft";
			$txtconsulta .= "   FROM isa_operaciones_items ioi, isa_operaciones_puertos iop, isa_puertos ip ";
			$txtconsulta .= "  WHERE ioi.id_operacion 	= " . $object->getProperty('id_operacion');
			$txtconsulta .= "    AND ioi.id_item 		= " . $Ope::Config::items_especiales->{'HIDROVIA'};
			$txtconsulta .= "    AND ioi.id_operacion	=  iop.id_operacion " ;
			$txtconsulta .= "    AND ioi.parada 		=  iop.parada " ;
			$txtconsulta .= "    AND iop.id_puerto  	=  ip.id_puerto " ;
			$txtconsulta .= "    AND ip.costa 			= 'PAR' " ;
			$txtconsulta .= "    AND ioi.parada	IN  (SELECT min(parada) FROM isa_operaciones_items
														WHERE 	id_operacion = " . $object->getProperty('id_operacion') . "
														AND 	id_item = " .  $Ope::Config::items_especiales->{'HIDROVIA'}
														. " )  " ;
			
			###$object->setTrace("Busco el item previamente cargado !!!!! : " . $txtconsulta . ' <br>');
			my $query		= Std::Query->new($object->{'CONEXION'});
			$lin_rec       = $query->queryrecord($txtconsulta);
			###$object->setTrace("LIN_REC  : " . $lin_rec->{'parada'} . ' <br>');

			if ( $lin_rec->{'parada'} )
			{
				$object->setTrace("Ya hay cargado tollDues en la parada anterior. Seccion desde  : " . $lin_rec->{'toll_section'} . ' <br>');																												 
				### la seccion desde es la del puerto. 
				$escalas->[$cantescalas]{'seccion_desde'}		= $lin_rec->{'toll_section'};
				$escalas->[$cantescalas]{'calado_entrada'}		= $lin_rec->{'sailing_draft'};
				
				
				$descontar_primer_puerto = 1;
			 
				my $queryst="";
				$queryst.=" SELECT ";
				$queryst.=" 	isa_puertos.id_puerto, ";
				$queryst.=" 	isa_puertos.toll_section, ";
				$queryst.=" 	isa_puertos.costa, ";
				$queryst.=" 	isa_operaciones_puertos.arrival_draft, ";
				$queryst.=" 	isa_operaciones_puertos.sailing_draft, ";
				$queryst.=" 	isa_operaciones_puertos.tn_carga, ";
				$queryst.=" 	isa_operaciones_puertos.parada ";
				$queryst.=" FROM isa_operaciones_puertos, isa_puertos ";
				$queryst.=" WHERE isa_operaciones_puertos.id_puerto	= isa_puertos.id_puerto ";
				$queryst.="  AND id_operacion 	= " . $object->getProperty('id_operacion');
				$queryst.="  AND parada 		=" . $object->getProperty('parada') . " " ;
				
				my $queryseccion		= Std::Query->new($object->{'CONEXION'});
				my $query_rec_sh 		= $queryseccion->queryrecord($queryst);
				$escalas->[$cantescalas]{'seccion_hasta'}	= $query_rec_sh->{'toll_section'};
				$escalas->[$cantescalas]{'id_puerto'}		= $query_rec_sh->{'id_puerto'};
				$escalas->[$cantescalas]{'costa'}			= $query_rec_sh->{'costa'};
				$escalas->[$cantescalas]{'tn_carga'}		= $query_rec_sh->{'tn_carga'};
				$escalas->[$cantescalas]{'calado_salida'}	= $query_rec_sh->{'sailing_draft'};
												
				
			}
			else
			{ 	
					# Si la operación inicia en recalada comienza de la sección 0.0
					if ($operacion->getProperty('inicio') eq "R")
						{
						## Recalada
						$escalas->[$cantescalas]{'seccion_desde'}		= "0.0";
						#$escalas->[$cantescalas]{'id_puerto_desde'}	= $object->getProperty('puerto_desde');
					 
						}

					# Si la operación inicia en zona común comienza de la sección 1.1
					if ($operacion->getProperty('inicio') eq "Z")
						{
							$escalas->[$cantescalas]{'seccion_desde'}	= "1.1";
							#$escalas->[$cantescalas]{'id_puerto_desde'}	=  $object->getProperty('puerto_desde');
						
						}
			
			
				#
				# Recorro cada una de las paradas de la operación
				#
				my $queryst="";
				$queryst.=" SELECT ";
				$queryst.=" 	isa_puertos.id_puerto, ";
				$queryst.=" 	isa_puertos.toll_section, ";
				$queryst.=" 	isa_puertos.costa, ";
				$queryst.=" 	isa_operaciones_puertos.arrival_draft, ";
				$queryst.=" 	isa_operaciones_puertos.sailing_draft, ";
				$queryst.=" 	isa_operaciones_puertos.tn_carga, ";
				$queryst.=" 	isa_operaciones_puertos.parada ";
				$queryst.=" FROM isa_operaciones_puertos, isa_puertos ";
				$queryst.=" WHERE isa_operaciones_puertos.id_puerto	= isa_puertos.id_puerto ";
				$queryst.="  AND id_operacion = " . $object->getProperty('id_operacion');
				$queryst.="  AND id_estado			= 'OK' ";
				$queryst.="  ORDER BY fecha_entrada_programada desc; ";
				
				###$object->setTrace("Recorro paradas --> " . $queryst);

				my $querypuertos= Std::Query->new($object->{'CONEXION'});
				$querypuertos->querymultiple($queryst);
				my $arreglopuertos	= $querypuertos->getfilas();
				my $cantpuertos   	= $querypuertos->getcantfilas();
				
				####$object->setTrace("Cant Puertos:  " 	. $cantpuertos);

				my $calado_final="";
				my $flag = 1;
				my $seccion_desde = "";
				
				for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
				{
				 
					if ( $flag )
					{	$flag = 0;
					}else{
						$escalas->[$cantescalas]{'seccion_desde'}	= $escalas->[$cantescalas-1]{'seccion_hasta'};
						
					}	
					#$object->setTrace("Arreglo puertos:  Puerto: " 				. $arreglopuertos->[$x_puertos]{'id_puerto'} );
					#$object->setTrace("Arreglo puertos:  Costa: " 				. $arreglopuertos->[$x_puertos]{'costa'} );
					#$object->setTrace("Arreglo puertos:  Toll Section: " 		. $arreglopuertos->[$x_puertos]{'toll_section'} );
					#$object->setTrace("Arreglo puertos: Calado de salida : " 	. $arreglopuertos->[$x_puertos]{'sailing_draft'} );
					
					$escalas->[$cantescalas]{'id_puerto'}		= $arreglopuertos->[$x_puertos]{'id_puerto'};
					$escalas->[$cantescalas]{'seccion_hasta'}	= $arreglopuertos->[$x_puertos]{'toll_section'};
					$escalas->[$cantescalas]{'costa'}			= $arreglopuertos->[$x_puertos]{'costa'};
					$escalas->[$cantescalas]{'tn_carga'}		= $arreglopuertos->[$x_puertos]{'tn_carga'};
					$escalas->[$cantescalas]{'calado_entrada'}	= $arreglopuertos->[$x_puertos]{'arrival_draft'};
					$escalas->[$cantescalas]{'calada_salida'}	= $arreglopuertos->[$x_puertos]{'sailing_draft'};
													
					$cantescalas++;
				} ## Fin for de todos los puertos.
				
				# Si la operación finaliza en recalada termina en la sección 0.0
				##$object->setTrace('LIN_REC!!!!! --> ' . $lin_rec->{'parada'} . 'xxx <br>');
				if ( $lin_rec->{'parada'}) 
					{ $cantescalas--;}
				else 
					{	
					
						if ($operacion->getProperty('fin') eq "R")
						{
							 # Guardo el Calado de Salida del Ultimo puerto
							$escalas->[$cantescalas]{'seccion_hasta'}	= "0.0";
							$escalas->[$cantescalas]{'seccion_desde'}	= $arreglopuertos->[$cantpuertos-1]{'toll_section'};
							$escalas->[$cantescalas]{'id_puerto'}		= $arreglopuertos->[$cantpuertos-1]{'id_puerto'};
							$escalas->[$cantescalas]{'calado_salida'} 	= $arreglopuertos->[$cantpuertos-1]{'sailing_draft'};
						}

						# Si la operación finaliza en zona común termina en la sección 1.1
						if ($operacion->getProperty('fin') eq "Z")
						{
							 # Guardo el Calado de Salida del Ultimo puerto
						
							$escalas->[$cantescalas]{'seccion_hasta'}		="1.1";
							$escalas->[$cantescalas]{'seccion_desde'}		= $arreglopuertos->[$cantpuertos-1]{'toll_section'};
							$escalas->[$cantescalas]{'id_puerto'}			= $arreglopuertos->[$cantpuertos-1]{'id_puerto'};
							$escalas->[$cantescalas]{'calado_salida'} 		= $arreglopuertos->[$cantpuertos-1]{'sailing_draft'};
							
						}
					}
				### fin de armado de escalas		
			} ### ITem de primera vez
	} ## existía operacion	

	my $tarifa = 0;
	###$object->setTrace(" CANT DE ESCALAS: " 				. $cantescalas);

	# No utilice el Draft real, sino el calado máximo del buque
	my $calado	= $buque->getProperty('calado');
	my $tonel	= $buque->getProperty('tonel');
	$object->setTrace("Calado buque ---> " 		. $calado);
	$object->setTrace("TRN buque ---> " 		. $buque->getProperty('tonel'));
	
	

	##$object->setTrace("Recorro y analizo desde el 2do. tramo y calculo toll contra el tramo anterior" );
	# Recorro y analizo desde el 2do. tramo y calculo toll contra el tramo anterior
	for (my $x_escala=1; $x_escala<=$cantescalas; $x_escala++)
	{
		my $btpercent = 0;
		my $dtpercent = 0;
			
		my $seccion_desde = "";
		my $seccion_hasta = "";
			
		$seccion_desde = $escalas->[$x_escala]{'seccion_desde'};
		$seccion_hasta = $escalas->[$x_escala]{'seccion_hasta'};
			
		###$object->setTrace(" PUERTO  -->" 					. $escalas->[$x_escala]{'id_puerto'});
		###$object->setTrace(" Escala -->" 					. $x_escala);
		

		my $cdd;
		
		# if ( $escalas->[$x_escala]{'costa'} eq "MAR")
		# {
		#	$object->setTrace("====== Calculo Toll Dues x MAR ===");
		if ( 	$escalas->[$x_escala]{'id_puerto'} eq $Ope::Config::puertos->{'BAHIA_BLANCA'} || 
								$escalas->[$x_escala]{'id_puerto'} eq $Ope::Config::puertos->{'NECOCHEA'})
			{
				$object->setTrace("====== Calculo Toll Dues x MAR ===");											
				if (  $escalas->[$x_escala]{'tn_carga'} )
				{
					$object->setTrace("Tonel " . $tonel);
					my $ft= 1.15;
					if ( $tonel <= 5000)
						{ $ft = 0.6;}
					elsif ( $tonel > 5000 && $tonel <=10000)	
						{ $ft = 0.85;}
					elsif ( $tonel > 10000 && $tonel <=17000)	
						{ $ft = 1;}	
					elsif ( $tonel > 17000 && $tonel <=24000)	
						{ $ft = 1.15;}	

					$object->setTrace("Puertos Mar: ft --> " . $ft);								
					if ( $escalas->[$x_escala]{'id_puerto'} eq $Ope::Config::puertos->{'BAHIA_BLANCA'})
					{
						$object->setTrace("tarifa Bahia --> carga: " . $escalas->[$x_escala]{'tn_carga'}  . " * 0.95 * " . 
															$ft . "+" .$escalas->[$x_escala]{'tn_carga'}  . " * 0.40 * " . $ft);
						$tarifa =  $escalas->[$x_escala]{'tn_carga'}  * 0.95 * $ft + $escalas->[$x_escala]{'tn_carga'}  * 0.40 * $ft;
					} else {
						$object->setTrace("tarifa Necochea --> carga: " . $escalas->[$x_escala]{'tn_carga'}  . " * 0.9978 * ft" . $ft );
						####$tarifa = $escalas->[$x_escala]{'tn_carga'}  * 0.80 * $ft ; Tarifa vieja cambio 07012021
						####$tarifa = $escalas->[$x_escala]{'tn_carga'}  * 0.8445 * $ft ;
						####$tarifa = $escalas->[$x_escala]{'tn_carga'}  * 0.9665 * $ft ; Tarifa hasta el 20/12/2023
						$tarifa = $escalas->[$x_escala]{'tn_carga'}  * 0.9978  * $ft ;
					}	
				}
				last;	
		} 
		# }			
		#elsif (  $escalas->[$x_escala]{'costa'} eq "PAR")
		else 
		{
			$object->setTrace(" ");		
			$object->setTrace("====== UPRIVER !!!! ======");
			$object->setTrace(" Analizo tramo: Desde-->" 		. $seccion_desde . " - Hasta-->" . $seccion_hasta );
				#
				# Busco orden de las secciones desde y hasta
				#
				my $queryst="";
				$queryst.=" SELECT ";
				$queryst.=" 	id_orden as id_orden_desde, ";
				$queryst.=" 	seccion as seccion_desde , ";
				$queryst.=" 	costa as costa_desde ";
				$queryst.=" FROM isa_toll_secciones_rios ";
				$queryst.=" WHERE 1=1 ";
				$queryst.="  AND seccion = '" . $seccion_desde . "' ";
								
				##$object->setTrace("Seccion Desde --> " . $queryst);

				my $querysecciones		= Std::Query->new($object->{'CONEXION'});
				my $query_rec_sd 		= $querysecciones->queryrecord($queryst);
				my $orden_desde 		= $query_rec_sd->{'id_orden_desde'};
												
				my $queryst="";
				$queryst.=" SELECT ";
				$queryst.=" 	id_orden as id_orden_hasta , ";
				$queryst.=" 	seccion as seccion_hasta , ";
				$queryst.=" 	costa as costa_hasta ";
				$queryst.=" FROM isa_toll_secciones_rios ";
				$queryst.=" WHERE 1=1 ";
				$queryst.="  AND seccion = '" . $seccion_hasta . "' ";
				## $object->setTrace("Seccion Hasta --> " . $queryst);

				my $query_rec_sh		= $querysecciones->queryrecord($queryst);
				my $orden_hasta 		= $query_rec_sh->{'id_orden_hasta'};
				$dif 				= $orden_hasta - $orden_desde;
				###$object->setTrace("Cant de secciones a recorrer !!!!! --> " . $dif);
				$seccion_siguiente 	= "";
				my $costa_siguiente 	= "";
				
				###$object->setTrace(" ORDEN!!!! -->>>>: Desde-->" 		. $orden_desde . 	" - Hasta-->" . $orden_hasta );
								
				while ( $orden_desde != $orden_hasta)
				{
				
					$queryst =" SELECT ";
					$queryst.=" 	seccion as seccion_siguiente , ";
					$queryst.=" 	costa as costa_siguiente ";
					$queryst.=" FROM isa_toll_secciones_rios ";
					$queryst.=" WHERE 1=1 ";
					##$object->setTrace("Siguiente seccion : -->  " . $queryst );
					$object->setTrace(" ");
					$object->setTrace("********************************************** ");
					my $tramo = $orden_desde;
					if ( $dif > 0 )
						{
							
							$orden_desde++;
							$object->setTrace("Subida  ");
							$queryst.="  AND id_orden = " . $orden_desde . " ";
							
						}
						else {
							$orden_desde--;
							$object->setTrace("Bajada ");
							$queryst.="  AND id_orden = " . $orden_desde . " ";
							
						}
						
					###$object->setTrace("Seccion siguiente --> " . $queryst);
					my $querysecciones		= Std::Query->new($object->{'CONEXION'});
					my $query_rec 			= $querysecciones->queryrecord($queryst);
					$seccion_siguiente 		= $query_rec->{'seccion_siguiente'};
					$costa_siguiente 		= $query_rec->{'costa_siguiente'};
					
					$object->setTrace("********************************************** ");
					$object->setTrace("T " . $tramo);
					#$object->setTrace("Seccion Hasta --> " . $seccion_siguiente);
					# $trace .= "********************************************** <br>";
					# $trace .= "Seccion Desde  --> " . $seccion_desde . "<br>";
					# $trace .= "Seccion Hasta --> " . $seccion_siguiente . "<br>";
					###$object->setTrace("Costa siguiente --> " . $costa_siguiente);
					##$object->setTrace("Costa --> " . $escalas->[$x_escala]{'costa'}	);
				
					if ($costa_siguiente  ne 'URU') 
					{
					
						if ( ($seccion_desde eq '1.1' && $seccion_siguiente eq '1.2') ||
							 ($seccion_siguiente eq '1.1' && $seccion_desde eq '1.2'))
						{
							if ($dif > 0)
							{
								##$object->setTrace("Estoy subiendo x el río  ");
								$object->setTrace("Si el calado de entrada es menor a 33.988 tomo Canal Garcia");
								if ( $escalas->[$x_escala]{'calado_entrada'} < 33.98819 
								&&    $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'CAMPANA'}
								&& 	  $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'ESCOBAR'}
								&&    $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'LIMA'} 
								&&    $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'PALMAS'} 
								&&    $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'ZARATE'} 
								)    
								{
									$object->setTrace("POR GARCIA --->>>>> " . $escalas->[$x_escala]{'calado_entrada'} );
									$tarifa += $object->TollDuesxCanalGarcia($tonel, $calado, 1);
								}
								else {
									$tarifa += $object->getTarifaPeaje( $seccion_desde ,
															$seccion_siguiente ,
															,$calado,
															$buque->getProperty('tonel'),
															34);
								}
							}			
							##TOll dues para nueva palmira, es igual para todas las terminales
							elsif ( $escalas->[$x_escala]{'id_puerto'} eq $Ope::Config::puertos->{'NUEVA_PALMIRA'})
							{
								$object->setTrace("POR GARCIA --->>>>> " . $escalas->[$x_escala]{'calado_entrada'} );
								$tarifa += $object->TollDuesxCanalGarcia($tonel, $calado, 1);
							} 
							else {
								$object->setTrace("Estoy bajando x el río  ");
								$object->setTrace("Calado Salida --> " .  $escalas->[$x_escala]{'calado_salida'});
								### COMENTADO PORQUE PARA BAJAR SIEMPRE SE TOMA EL CANAL DE MITRE!!!!. 29-10-2018 MQ
								# if ( $escalas->[$x_escala]{'calado_salida'} < 31.98819 
								# &&    $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'CAMPANA'}
								# && 	  $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'ESCOBAR'}
								# &&    $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'LIMA'} 
								# &&    $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'PALMAS'} 
								# &&    $escalas->[$x_escala]{'id_puerto'} ne $Ope::Config::puertos->{'ZARATE'} 
								# )    
								# {
									# $object->setTrace("POR GARCIA --->>>>> " . $escalas->[$x_escala]{'calado_salida'} );
									# $tarifa += $object->TollDuesxCanalGarcia($tonel, $calado, 1);
								# }
								# else {
								
									$tarifa += $object->getTarifaPeaje( $seccion_desde ,
															$seccion_siguiente ,
															,$calado,
															$buque->getProperty('tonel'),
															34);
								# }
							}
							
								
						} elsif ((($seccion_desde eq "1.3") && ($seccion_siguiente eq "2.0")) ||
								 (($seccion_desde eq "2.0") && ($seccion_siguiente eq "1.3"))
								
							)
						 {
							$object->setTrace("de 1.3 a 2.0....sumo los 34 mas los 25");
							
							$object->setTrace("PARADA --> " . $object->getProperty('parada'));
							if ( $lin_rec->{'parada'})
							{
								$tarifa += $object->getTarifaPeaje( '1.3' ,
															'1.3' ,
															,$calado,
															$buque->getProperty('tonel'),
															34);
							
							}	
								#Me mantengo dentro de la tabla 2 - Calado de diseño de la ruta es 25
							$object->setTrace("Tabla 2 - Calado de diseño 25 ");
							
							$tarifa_seccion_extra = $object->getTarifaPeaje($seccion_desde,
																		$seccion_siguiente,$calado,
																		$buque->getProperty('tonel'),25);
																		
							$object->setTrace("Tarifa seccion extra --> " . $tarifa_seccion_extra);
							$tarifa += $tarifa_seccion_extra;
							
																				
						} elsif ((($seccion_desde eq "2.0") && ($seccion_siguiente eq "2.1")) ||
								 (($seccion_desde eq "2.1") && ($seccion_siguiente eq "2.0")) 
							)
						 {
							#Me mantengo dentro de la tabla 2 - Calado de diseño de la ruta es 25
							$object->setTrace("Tabla 2 - Calado de diseño 25 ");
							$tarifa += $object->getTarifaPeaje($seccion_desde,$seccion_siguiente,$calado,
																				$buque->getProperty('tonel'),25);
							
						}	
						else {
					
							$tarifa += $object->getTarifaPeaje( $seccion_desde ,
															$seccion_siguiente ,
															,$calado,
															$buque->getProperty('tonel'),
															34);
						}									
						$seccion_desde = $seccion_siguiente;									
					 }
					else 
					{
						$object->setTrace("SIGO!!!!");
						
						# if ( $dif > 0 )
							 # {$orden_desde++;}
						 # else 
							 # {$orden_desde--;}
						$object->setTrace("ORDEN desde --> " . $orden_desde);	 
						$object->setTrace("ORDEN hasta --> " . $orden_hasta);
					}
					$object->setTrace("Suma de tramos--> " . $tarifa);	
				} ## Fin while
				
				my $puerto_anterior = $escalas->[$x_escala-1]{'id_puerto'};
				$object->setTrace("Tarifa Total Toll Dues  antes del fin: " . $tarifa);
				
				if ( $lin_rec->{'parada'} )
					 { $puerto_anterior = $lin_rec->{'id_puerto'}};
				
				$object->setTrace("ORDEN desde --> x" . $orden_desde 	. "x ");	 
				$object->setTrace("ORDEN hasta --> x" . $orden_hasta	. "x ");				
				$object->setTrace("Puerto 1 --> x" . $puerto_anterior	. "x ");	 
				$object->setTrace("Puerto 2 --> x" . $escalas->[$x_escala]{'id_puerto'} . "x ");
				my $obj_puertoant 	= Ope::Puerto->new($object->getProperty('CONEXION'),$puerto_anterior);
				my $obj_puertoact 	= Ope::Puerto->new($object->getProperty('CONEXION'), $escalas->[$x_escala]{'id_puerto'});
				
				if ( ($orden_desde == $orden_hasta) && ($escalas->[$x_escala]{'id_puerto'} ne $puerto_anterior) && 
						($obj_puertoant->getProperty('descrip_general') ne $obj_puertoact->getProperty('descrip_general'))
						&& ( $object->getProperty('parada') ne 1) ) 
				{
				
					 
					$queryst =" SELECT ";
					$queryst.=" 	seccion as seccion_siguiente , ";
					$queryst.=" 	costa as costa_siguiente ";
					$queryst.=" FROM isa_toll_secciones_rios ";
					$queryst.=" WHERE 1=1 ";
					$queryst.="  AND id_orden = " . $orden_desde . " ";
					
						
					$object->setTrace("Seccion siguiente cuando llegamos al mismo orden --> " . $queryst);
					my $querysecciones		= Std::Query->new($object->{'CONEXION'});
					my $query_rec 			= $querysecciones->queryrecord($queryst);
					$seccion_siguiente 		= $query_rec->{'seccion_siguiente'};
					$costa_siguiente 		= $query_rec->{'costa_siguiente'};
					
					$object->setTrace("********************************************** ");
					$object->setTrace("Seccion Desde  --> " . $seccion_desde);
					$object->setTrace("Seccion Hasta --> " . $seccion_siguiente);
					$object->setTrace("Costa siguiente --> " . $costa_siguiente);
					$object->setTrace("Costa --> " . $escalas->[$x_escala]{'costa'}	);
					
					$object->setTrace("seccion_desde--> " . $seccion_desde);
					$object->setTrace("seccion_siguiente--> " . $seccion_siguiente);
					
					if ( $obj_puertoant->getProperty('toll_section') eq $obj_puertoact->getProperty('toll_section'))
					{
					
						if (	(($seccion_desde eq "1.3") && ($seccion_siguiente eq "2.0")) ||
								(($seccion_desde eq "2.0") && ($seccion_siguiente eq "1.3"))
								
							)
						{
						
							$object->setTrace("de 1.3 a 2.0....sumo los 34 mas los 25");
							$tarifa += $object->getTarifaPeaje( $seccion_desde ,
																$seccion_siguiente ,
																,$calado,
																$buque->getProperty('tonel'),
																34,
																);
							#Me mantengo dentro de la tabla 2 - Calado de diseño de la ruta es 25
							$object->setTrace("Tabla 2 - Calado de diseño 25 ");
							$tarifa_seccion_extra = $object->getTarifaPeaje($seccion_desde,
																			$seccion_siguiente,$calado,$buque->getProperty('tonel'),25);
							$object->setTrace("Tarifa seccion extra --> " . $tarifa_seccion_extra);
							$tarifa += $tarifa_seccion_extra;
						} 
						elsif ( (($seccion_desde eq "2.0") && ($seccion_siguiente eq "2.1")) ||
								(($seccion_desde eq "2.1") && ($seccion_siguiente eq "2.0"))
							)
						{
							#Me mantengo dentro de la tabla 2 - Calado de diseño de la ruta es 25
							$object->setTrace("Tabla 2 - Calado de diseño 25 ");
							$tarifa += $object->getTarifaPeaje($seccion_desde,$seccion_siguiente,$calado,$buque->getProperty('tonel'),25);
						}	
						else
						{
							$tarifa += $object->getTarifaPeaje( $seccion_desde ,
																$seccion_siguiente ,
																,$calado,
																$buque->getProperty('tonel'),
																34);
						}
					}	
				}	
			

		} ### Puertos upriver
		
		
	}	### Fin escalas	

	$object->setTrace("Tarifa Total Toll Dues : " . $tarifa);
	
	my $tarifa_bruta = $tarifa;	
	
	if ( $regla ne 0 )
	{
		if ($reglaaux->getProperty('valor1') )
		{
			if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
			{
				$tarifa 			= $reglaaux->getProperty('valor1');
		
			}
			elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
			{
				$tarifa 			= $tarifa - ($tarifa * $reglaaux->getProperty('valor1')/100);
			}
		} else {
			$regla = 0;
		}	
				
	}
	
	
	$object->setTrace(' TOLL Cambios en 1p --> dif:  ' . $dif . ' PRimer p ' . $descontar_primer_puerto . ' Parada ' .  $lin_rec->{'parada'});
		
	if ( $lin_rec->{'parada'} && $descontar_primer_puerto && $escalas->[$cantescalas]{'costa'} ne 'MAR')
	{
	
		
		 if ( $operacion->getProperty('id_estado_actual') eq 'BO')
		 {
		
			 my $txtconsulta = "";
			 
			 $object->setTrace("Calado Salida Primer puerto Parana  --> " .  $lin_rec->{'sailing_draft'} );
			$object->setTrace("Calado Salida Final --> " .  $escalas->[$cantescalas]{'calado_salida'});
			
			if ( 	$escalas->[$cantescalas]{'calado_salida'} > 33.98819
					&&   $lin_rec->{'id_puerto'} ne $Ope::Config::puertos->{'CAMPANA'}
					&& 	 $lin_rec->{'id_puerto'} ne $Ope::Config::puertos->{'ESCOBAR'}
					&&   $lin_rec->{'id_puerto'} ne $Ope::Config::puertos->{'LIMA'} 
					&&   $lin_rec->{'id_puerto'} ne $Ope::Config::puertos->{'PALMAS'} 
					&&   $lin_rec->{'id_puerto'} ne $Ope::Config::puertos->{'ZARATE'}
					&& 	 $lin_rec->{'sailing_draft'} < 33.98819
			)
			{
				$object->setTrace("Contemplo diferencias de calados " );
				 
				$object->setTrace("Sumo diferencia x Canal Mitre sobre Canal García");
				
				
				if ( $dif < 0) 
				{
				
					$tarifa_seccion_extra = 2163.91 - $tarifa_seccion_extra ;
				} else 
				{	
					if (  $seccion_siguiente eq "2.0" || $seccion_siguiente eq "2.1" )
					{
						$tarifa_seccion_extra = $tarifa_seccion_extra * 2;
					}	
					$tarifa_seccion_extra = $tarifa_seccion_extra + 2163.91;
				}	
			}
			$object->setTrace("TARIFA SECCION EXTRA  --> " . $tarifa_seccion_extra);
			 if ( $dif < 0 )
			 {	
				 my $descuento = $tarifa_bruta - $tarifa;
				 $txtconsulta  = " UPDATE isa_operaciones_items ";
				 $txtconsulta.= "   SET precio_unitario_cotiz 	 = precio_unitario_cotiz - "		. $tarifa_seccion_extra
									 . " ,precio_total_cotiz		 = precio_total_cotiz 	- " 	. $tarifa_seccion_extra
									 . " ,precio_unitario_real	 = precio_unitario_real - " 	. $tarifa_seccion_extra
									 . " ,precio_total_real 		 = precio_total_real 	- "		. $tarifa_seccion_extra
									 . " ,precio_bruto_total		 = precio_bruto_total 	- " 	. $tarifa_seccion_extra
									 . " " ;
				 $txtconsulta.= "  WHERE id_operacion 	= " . $object->getProperty('id_operacion');
				 $txtconsulta.= "    AND id_item 		= " . $Ope::Config::items_especiales->{'HIDROVIA'};
				 $txtconsulta.= "    AND parada 		= " . $lin_rec->{'parada'};
			 } else
			 {
				 $txtconsulta  = " UPDATE isa_operaciones_items ";
				 $txtconsulta.= "   SET precio_unitario_cotiz 	 = precio_unitario_cotiz + "		. $tarifa_seccion_extra
									 . " ,precio_total_cotiz		 = precio_total_cotiz 	+ " 	. $tarifa_seccion_extra
									 . " ,precio_unitario_real	 = precio_unitario_real + " 	. $tarifa_seccion_extra
									 . " ,precio_total_real 		 = precio_total_real 	+ "		. $tarifa_seccion_extra
									 . " ,precio_bruto_total		 = precio_bruto_total 	+ " 	. $tarifa_seccion_extra . " " ;
				 $txtconsulta.= "  WHERE id_operacion 	= " . $object->getProperty('id_operacion');
				 $txtconsulta.= "    AND id_item 		= " . $Ope::Config::items_especiales->{'HIDROVIA'};
				 $txtconsulta.= "    AND parada 		= " . $lin_rec->{'parada'};
			
			 } 
			 $object->setTrace('Actualizo el item HIDROVIA : ' . $txtconsulta);
			 my $query		= Std::Query->new($object->{'CONEXION'});
			 $query->ejecuta($txtconsulta);	
		
		 }
	 }	
	
	
	
	#$Std::Config::debugging_digikol->ShowOnDebug('ID_REGLA COMERCIAL  --> : ' . $regla . '<br>');
	#$Std::Config::debugging_digikol->ShowOnDebug('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa . '<br>');
	

	if ($tarifa == 0)
	{
				$object->setProperty('precio_total',		0);
				$object->setProperty('descuento_ac',		0);
				$object->setProperty('precio_bruto_total',	0);
				$object->setProperty('cant',				0);
				$object->setProperty('precio_unitario',		0);
				$object->setProperty('id_regla',		0);
				
	}
	else
	{
				$object->setProperty('precio_total',		$tarifa);
				$object->setProperty('descuento_ac',		$tarifa_bruta -  $tarifa);
				$object->setProperty('precio_bruto_total',	$tarifa_bruta);
				$object->setProperty('cant',			1);
				$object->setProperty('precio_unitario',	$tarifa);
				$object->setProperty('id_regla', $regla);
	}
	
	

	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> TOLL DUES <br> ' . $object->getProperty('traces') . "<br>");
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');
}


sub CalculoAgencyFee{
	my $object 			= shift;
	my $reglaaux		= shift; 
	
	

	my $tarifa	= 0;
	my $regla	= $reglaaux->getProperty('id_regla');
	my $puertoaux;
	my $costa = "";
	my $fee_cobrado = 0;
	my $primer_parada_up = "";
	my $tarifa_bruta = 0;
	
	if (!$object->getProperty('id_puerto'))
	{
		$object->setError('No se cargó Puerto.');
		return;
	}
	
	
	if ( !$object->getProperty('costa'))
	{
		$puertoaux	= Ope::Puerto->new($object->{'CONEXION'},$object->getProperty('id_puerto'));
		$costa 		= $puertoaux->getProperty('costa');
	} 
	else
	{
		$costa = $object->getProperty('costa');
	}
	
	my $tipo_carga = $object->getProperty('tipo_carga');
	my $tn_carga   = $object->getProperty('tn_carga');

	if (!$tipo_carga)
	{
		$object->setError('No se recibió el Tipo de Carga.');
		return;
	}
	if (!$tn_carga)
	{
		$object->setError('No se recibió la Cantidad de Toneladas de la Carga.');
		return;
	}

	#
	# Recorro cada una de las paradas de la operación
	#
	
	$object->setTrace("Carga " 			. $tn_carga);
	$object->setTrace("Tipo Carga  " 	. $tipo_carga);
	
	my $arreglo_puertos;
	my $v_tncarga	= 0.00;
	my $cantpuaf 	= 0;
	my $puerto_ant 	= "";
	my $cantfees 	= 0;
	
	if ( $object->getProperty('id_operacion'))
	{
		#### Hay que averiguar si hay otro Agency Fee cargado para UPriver y recalcularlo para ese puerto con
		#### con la suma de cargas. 
		my  $txtconsulta  = " SELECT iop.*, ip.costa, ip.id_grupo, ip.descrip_general, ioi.id_item ";
		$txtconsulta .= "   FROM  isa_puertos ip, isa_operaciones_puertos iop 
										LEFT JOIN isa_operaciones_items ioi ON ( ioi.id_item = " 
												. $Ope::Config::items_especiales->{'AGENCY_FEE'} . 
												" AND ioi.id_operacion = iop.id_operacion ) " ;
		$txtconsulta .= "  WHERE iop.id_operacion 	= " . $object->getProperty('id_operacion');
		$txtconsulta .= "    AND iop.id_puerto  	=  ip.id_puerto " ;
		$txtconsulta .= "  ORDER BY iop.parada " ;
		
		$object->setTrace("CalculoAgencyFee --> Consulto operacion  : ---> ".  $txtconsulta );
		
		my $queryaf		= Std::Query->new($object->{'CONEXION'});
		$queryaf->querymultiple($txtconsulta);
		my $arreglopuaf	= $queryaf->getfilas();
		$cantpuaf   	= $queryaf->getcantfilas();
		
		$object->setTrace("CalculoAgencyFee --> cant puertos : ---> ".  $cantpuaf );
	
		for (my $x_puertos=0; $x_puertos<$cantpuaf; $x_puertos++)
		{
			
			if ($arreglopuaf->[$x_puertos]{'tipo_carga'} ne  $tipo_carga)
			{
				$object->setError('No se puede sumar las toneladas sino son el mismo tipo de carga!!!');
				return;
			}
			
			$object->setTrace("CalculoAgencyFee --> Puerto ANT : ---> ".  $puerto_ant );
			$object->setTrace("CalculoAgencyFee --> descrip_general : ---> ".  $arreglopuaf->[$x_puertos]{'descrip_general'} );
			if ( $puerto_ant ne $arreglopuaf->[$x_puertos]{'descrip_general'})
			{
				$puerto_ant 							= $arreglopuaf->[$x_puertos]{'descrip_general'};
				$arreglo_puertos->[$cantfees]{'parada'} 	= $arreglopuaf->[$x_puertos]{'parada'};
				$arreglo_puertos->[$cantfees]{'puerto'} 	= $puerto_ant;
				$object->setTrace("CalculoAgencyFee --> Parada : ---> ".  $arreglo_puertos->[$cantfees]{'parada'} );
				$cantfees++;
				
			}	
			$v_tncarga = $v_tncarga + $arreglopuaf->[$x_puertos]{'tn_carga'};
			
			# if ( $arreglopuaf->[$x_puertos]{'id_item'} ) 
				# {	$fee_cobrado = 1; } 
			
			
		} ### fin for	
	} ### Existe operacion.
	


	if ($costa eq 'URU')
	{
		
		my $tarifa_tns = 0;
		my $tarifa_dias = 0;

		if ($tn_carga <= 5000) {
			$tarifa_tns = $object->getParametroPrecio('FEE_TNS_MENOR_5000');
		}
		if ($tn_carga > 5000) {

			$tarifa_tns = $object->getParametroPrecio('FEE_TNS_MAYOR_5000');
		}	
		
		if (!$object->getProperty('dias'))
		{

			if ($object->getProperty('obj_fecha_desde') && $object->getProperty('obj_fecha_hasta'))
				{
				  my $fecha_hasta = $object->getProperty('obj_fecha_hasta');
				  my $fecha_desde = $object->getProperty('obj_fecha_desde');
				  $object->setProperty('dias',$fecha_hasta->restofecha($fecha_desde) + 1);
				}
			else
				{
				  $object->setProperty('dias',1);
				}
		}
	
		my $cant_dias = $object->getProperty('dias');
		my $dias_a_facturar = $cant_dias - 2;
		
		
		$Std::Config::debugging_digikol->ShowOnDebug('cant_dias--> : ' .  $cant_dias . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('dias_a_facturar--> : ' .  $dias_a_facturar . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('precio fee--> : ' .  $object->getParametroPrecio('FEE_URU_X_DIA') . '<br>');




		if ($dias_a_facturar > 0) {
			$tarifa_dias = $object->getParametroPrecio('FEE_URU_X_DIA') * $dias_a_facturar;
		}

	
		$tarifa = $tarifa_tns + $tarifa_dias;
		
		$tarifa_bruta = $tarifa;

		if ( $regla ne 0 )
		{
			if ($reglaaux->getProperty('valor1') )
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa = $reglaaux->getProperty('valor1');
			
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa = $tarifa - ($tarifa * $reglaaux->getProperty('valor1')/100);
				}
			} else {
				$regla = 0;
			}	
					
		}


	}else  ### Otra costa
	{
		if ($v_tncarga )
		{
			$tn_carga = $v_tncarga;
		}	
		
		my $importe_base = 0.00;
		if ( $tipo_carga eq 'D' || $tipo_carga eq 'F' ) {
			$importe_base = $object->getParametroPrecio('PRECIO_BASE_AGENCY_FEE_DRY'); 
	
		} else 
		{ 
			$importe_base = $object->getParametroPrecio('PRECIO_BASE_AGENCY_FEE_LIQUID'); 
		}
	


		
	
		# Obtener Cuanto Porcentaje mas alla del minimo.
		my $porcentaje_extra = 0;
		# Para cargas tipo DRY    
		# Calculo Porcentaje Extra
		# Menor a 14999   0 %
		# Hasta   19999  25 %
		# Desde Ahi Cada 5000 Tn se agrega 5 %
		if ( $tipo_carga eq 'D' || $tipo_carga eq 'F') {
			if ($tn_carga < 14999) {
				$porcentaje_extra = 1.0;
			} elsif ($tn_carga < 19999) {
				$porcentaje_extra = 1.25;
			} else {
				$porcentaje_extra = 1.25 ; # + (0.05 * (($tn_carga - 19999) % 5000));  
				for (my $i = 19999; $i < $tn_carga; $i=$i+5000) {
					$porcentaje_extra += .05;
				}
			}
		} 
	
		# Para cargas tipo LIQUID
		# Calculo Porcentaje Extra
		# Menor a 14999   0 %
		# Hasta   44999  20 %
		# Desde Ahi Cada 20000 Tn se agrega 10 %
		if ( $tipo_carga eq 'L' ) {
			if ($tn_carga < 14999) {
				$porcentaje_extra = 1.0;
			} elsif ($tn_carga < 44999) {
				$porcentaje_extra = 1.20;
			} else {
				$porcentaje_extra = 1.20 ; # + (0.05 * (($tn_carga - 19999) % 5000));  
				for (my $i = 44999; $i < $tn_carga; $i=$i+20000) {
					$porcentaje_extra += 0.1;
				}
			}
		}
		
		$object->setTrace("Porcentaje  " 	. $porcentaje_extra);
		$object->setTrace("Carga " 	. $tn_carga);
		$object->setTrace("Importe Base " 	. $importe_base);
		$tarifa = $importe_base * $porcentaje_extra;    
		

		$object->setTrace("Tarifa Total " . $tarifa);

		$tarifa_bruta = $tarifa;
		
		if ( $regla ne 0 )
		{
			if ($reglaaux->getProperty('valor1') )
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa 			= $reglaaux->getProperty('valor1');
			
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa 			= $tarifa - ($tarifa * $reglaaux->getProperty('valor1')/100);
				}
			} else {
				$regla = 0;
			}	
					
		}
		
		$object->setTrace("Cant Fees -->  " 	. $cantfees);
		my $tarifa1 = $tarifa;
		my $flag = 0;

		if ( $cantfees && $cantpuaf > 1)
		{
			for ( my $m=0; $m< $cantfees ; $m++)
			{
				my $query		= Std::Query->new($object->{'CONEXION'});
				my $descuento = $tarifa_bruta - $tarifa1;
				my  $txtconsulta  = " SELECT 'Y' as existeParada ";
				$txtconsulta .= "   FROM  isa_operaciones_items " ; 
				$txtconsulta .= "  WHERE id_operacion 	= " . $object->getProperty('id_operacion');
				$txtconsulta .= "    AND parada  		= " . $arreglo_puertos->[$m]{'parada'} ;
				$txtconsulta .= "    AND id_item  		= " . $Ope::Config::items_especiales->{'AGENCY_FEE'} ;
				$object->setTrace("Existe Parada  -->  " .  $txtconsulta . ' <br>');
			
				my $query_rec    = $query->queryrecord($txtconsulta);
				my $existeParada = $query_rec->{'existeParada'};
	
				if ( $existeParada )
				{
				
					### Actualizo el item ya generado
					$txtconsulta  = " UPDATE isa_operaciones_items ";
					$txtconsulta .= "   	SET precio_unitario_cotiz = " 		. $tarifa1
									. " ,precio_total_cotiz = " 	. $tarifa1
									. " ,precio_unitario_real = " 	. $tarifa1
									. " ,precio_total_real = " 		. $tarifa1
									. " ,precio_bruto_total = " 	. $tarifa_bruta
									. " ,descuento_ac = " 			. $descuento
									. " ,id_regla = " 				. $regla . " " ;
					$txtconsulta .= "  	WHERE id_operacion 		= " . $object->getProperty('id_operacion');
					$txtconsulta .= "    	AND id_item 		= " . $Ope::Config::items_especiales->{'AGENCY_FEE'};
					$txtconsulta .= "    	AND parada 			= " . $arreglo_puertos->[$m]{'parada'} ;
			
					$object->setTrace("Actualizo el item -->  " .  $txtconsulta . ' <br>');
				
					$query->ejecuta($txtconsulta);	
					
					$puertoaux	= Ope::Puerto->new($object->{'CONEXION'},$object->getProperty('id_puerto'));

				
					if ( $puertoaux->getProperty('descrip_general') eq $arreglo_puertos->[$m]{'puerto'})
					{
						$tarifa1 = 0;
						$flag	 = 1;
						
					} else {
						$flag = 0;
					}	
				} else {
					$tarifa1 = $tarifa;

				}	


			}	
		}	
		$tarifa = $tarifa1;
	}
	if ($tarifa == 0 )
	{
		$object->setProperty('precio_total',		0);
		$object->setProperty('descuento_ac',		0);
		$object->setProperty('precio_bruto_total',	0);
		$object->setProperty('cant',				0);
		$object->setProperty('precio_unitario',		0);
		$object->setProperty('id_regla',		0);		
					
	}
	else
	{
		$object->setProperty('precio_total',		$tarifa);
		$object->setProperty('descuento_ac',		$tarifa_bruta -  $tarifa);
		$object->setProperty('precio_bruto_total',	$tarifa_bruta);
		$object->setProperty('cant',			1);
		$object->setProperty('precio_unitario',	$tarifa);
		$object->setProperty('id_regla', $regla);
	}

	$Std::Config::debugging_digikol->ShowOnDebug('ID_REGLA COMERCIAL  --> : ' . $regla . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa . '<br>');
		
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> AGENCY FEE <br> ' . $object->getProperty('traces') . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');

}


sub getTarifaPeaje{
	my $object 			= shift;
	my $seccion_desde	= shift;
	my $seccion_hasta	= shift;
	my $vmd				= shift;
	my $tonel			= shift;
	my $cdd				= shift;
	my $tramos			= shift;

	my $crd = $object->getParametroPrecio('CALADO_REFERENCIA_HIDROVIA'); # Valor Constante 15

	$object->setTrace("Calado buque: " . $vmd);
	my $xxx;
	if ($vmd < $crd)
		{$xxx = $crd;}
	elsif (($crd <= $vmd) && ($vmd < $cdd))
		{$xxx = $vmd;}
	elsif ($vmd >= $cdd)
		{$xxx = $cdd;}
	else
		{
			$object->setError('Error de Calculo para hidrovía. Parámetros de calculo no válidos.');
			return;
		}

	$object->setTrace("cf --> " . $xxx . ' - ' . $crd . '/' . $vmd);	
	my $cf = ($xxx - $crd) / $vmd; # Calculo el Factor de Corrección
	$cf = sprintf("%.10f",  $cf);
	$object->setTrace("Factor de corrección " . $cf);

	my ($btpercent, $dtpercent) = $object->getPorcentajesPeajes($seccion_desde,$seccion_hasta);

	$object->setTrace("Porc. Balizamiento : " 	. $btpercent);
	$object->setTrace("Porc. Dragado : " 		. $dtpercent);
	$object->setTrace("cf : " . $cf);
	$object->setTrace("TRN : " . $tonel);
	$object->setTrace("vmd : " . $vmd);

	my $bt = 0;
	my $dt = 0;
	my $bt = $object->getParametroPrecio('PRECIO_UNITARIO_BUOYAGE_HIDROVIA') * $tonel * ($btpercent / 100);				# Calculo el Buoyage Tariff
	##if ( $tramos ne 'ida')
	#{
		$dt = $object->getParametroPrecio('PRECIO_UNITARIO_DREDGING_HIDROVIA') * $tonel * ($dtpercent / 100) * $cf;		# Calculo el Dredging Tariff
	#}
	
	my $tarifa = ($bt + $dt); # Tarifa = (Buoyage + Dredging)
	$object->setTrace("Buoyage:  " . $bt);
	$object->setTrace("Dreadging:  " . $dt);
	$object->setTrace("Tramo:  " . $tarifa);

	return $tarifa;
}

sub getTarifaRiovia{
	my $object 			= shift;
	my $calado			= shift;
	my $tonel			= shift;

	my $cr 	= $object->getParametroPrecio('CALADO_REFERENCIA_RIOVIA'); # Valor Constante 15
	my $cdd = $object->getParametroPrecio('PROF_NOMINAL_RIOVIA'); # Valor Constante 32

	my $xxx;
	if ($calado < $cr)
		{$xxx = $cr;}
	elsif (($cr <= $calado) && ($calado < $cdd))
		{$xxx = $calado;}
	elsif ($calado >= $cdd)
		{$xxx = $cdd;}
	else
		{
			$object->setError('Error de Calculo para riovía. Parámetros de calculo no válidos.');
			return;
		}

	my $cf = ($xxx - $cr) / $calado ; # Calculo el Factor de Corrección

	$object->setTrace('Factor de Corrección: ' . $cf);

	my $bt = $object->getParametroPrecio('PRECIO_BASICO_RIOVIA') * $tonel * ($object->getParametroPrecio('PORC_BUOYAGE_RIOVIA') / 100);				# Calculo el Buoyage Tariff
	my $dt = $object->getParametroPrecio('PRECIO_BASICO_RIOVIA') * $tonel * ($object->getParametroPrecio('PORC_DREDGING_RIOVIA') / 100) * $cf;		# Calculo el Dredging Tariff

	my $tarifa = ($bt + $dt); # Tarifa = (Buoyage + Dredging)

	$object->setTrace('Buoyage: ' . $bt);
	$object->setTrace('Dredging: ' . $dt);
	$object->setTrace('Total: ' . $tarifa);

	return $tarifa;
}


sub getPorcentajesPeajes{
	my $object 			= shift;
	my $seccion_desde	= shift;
	my $seccion_hasta	= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "SELECT * ";
	$query_stmt .= " FROM isa_porcentajes_tolls ";
	$query_stmt .= " WHERE seccion_desde = '" . $seccion_desde . "' ";
	$query_stmt .= "   AND seccion_hasta = '" . $seccion_hasta . "' ";

	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	if ($query_rec->{'buoyage'} eq "")
		{
			$object->setError('No se encontró porcentajes de Buoyage para el calculo de hidrovia.' . $seccion_desde . "/" . $seccion_hasta);
			return;
		}

	return $query_rec->{'buoyage'}, $query_rec->{'dredging'};
}


sub CalculoPilotajeRiodelaPlata{
	my $object 		= shift;
	my $reglaaux 	= shift;
	my $trace;
    my $id_operacion 	= $object->getProperty('id_operacion');
    my $operacion;
	my $regla			= $reglaaux->getProperty('id_regla');
	my $tarifa_total 	= 0.0;
	my $costa_inicio = 'R';
	my $costa_fin	 = 'R';
	
	
    my $cantescalas = 0; 
    my $escalas;
    $Std::Config::debugging_digikol->ShowOnDebug('Calculo Rio de la plata  <br>');
	if (!$id_operacion)
	{
		
			
			## Verifico si entra por cálculo manual de sección individual
            $Std::Config::debugging_digikol->ShowOnDebug('Entro por cálculos ... <br>');
            
			# if (!$object->getProperty('puerto_desde'))
				# {
					# $object->setError('No se recibió el Número de la Operacion o los datos de las secciones.');
					# return;
				# }
			# else
				# {
				 # $cantescalas++;
				 # $escalas->[$cantescalas]{'costa'}		= $object->getProperty('costa_desde');
				 # $escalas->[$cantescalas]{'id_puerto'}	= $object->getProperty('puerto_desde');
				# }

			if (!$object->getProperty('puerto_hasta'))
				{
					$object->setError('No se recibió el Número de la Operacion o los datos de las secciones.');
					return;
				}
			else
				{
				$cantescalas++;
				$escalas->[$cantescalas]{'costa'}			= $object->getProperty('costa_hasta');
				$escalas->[$cantescalas]{'id_puerto'}		= $object->getProperty('puerto_hasta');
				$escalas->[$cantescalas]{'arrival_draft'}	= $object->getProperty('arrival_draft');
				$escalas->[$cantescalas]{'sailing_draft'}	= $object->getProperty('sailing_draft');
				}
	}
	else
	{
		
			$operacion	= Ope::Operacion->new($object->getProperty('CONEXION'),$id_operacion);
			$costa_inicio = $operacion->getProperty('inicio');
			$costa_fin	 = $operacion->getProperty('fin');
		
			
			#
			# Recorro cada una de las paradas de la operación
			#
			my $queryst="";
			$queryst.=" SELECT ";
			$queryst.=" 	isa_puertos.id_puerto, ";
			$queryst.=" 	isa_puertos.costa, ";
			$queryst.=" 	isa_operaciones_puertos.arrival_draft, ";
			$queryst.=" 	isa_operaciones_puertos.sailing_draft, ";
			$queryst.=" 	isa_operaciones_puertos.parada, ";
			$queryst.=" 	isa_operaciones_puertos.fondeo_rpl ";
			$queryst.=" FROM isa_operaciones_puertos, isa_puertos ";
			$queryst.=" WHERE isa_operaciones_puertos.id_puerto	= isa_puertos.id_puerto ";
			$queryst.="  AND id_operacion = " . $id_operacion;
			$queryst.="  AND id_estado			= 'OK' ";
			$queryst.="  ORDER BY parada; ";

			my $querypuertos= Std::Query->new($object->{'CONEXION'});
			$querypuertos->querymultiple($queryst);
			my $arreglopuertos	= $querypuertos->getfilas();
			my $cantpuertos   	= $querypuertos->getcantfilas();

			for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
			{
				$cantescalas++;
				$escalas->[$cantescalas]{'costa'}			= $arreglopuertos->[$x_puertos]{'costa'};
				$escalas->[$cantescalas]{'id_puerto'}		= $arreglopuertos->[$x_puertos]{'id_puerto'};
				$escalas->[$cantescalas]{'arrival_draft'}	= $arreglopuertos->[$x_puertos]{'arrival_draft'};
				$escalas->[$cantescalas]{'sailing_draft'}	= $arreglopuertos->[$x_puertos]{'sailing_draft'};
				##$escalas->[$cantescalas]{'fondeo'} 			= $arreglopuertos->[$x_puertos]{'fondeo_rpl'};
			}
	}			
		my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),	$object->getProperty('id_buque'));
		if ( !$buque->getProperty('id_buque') )
			{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}

		 my $costaanterior		= "ZZZ";
		 my $caladomaximopasada	= 0;
		 my $caladomaximoactual = 0;
		 my $pasadas			= 0;
		 my @calado_pasadas		= [];
		 ###my @fondeo_pasadas		= [];

		#$object->setTrace('Recorro las escalas realizadas y calculo el calado maximo');
		##$object->setTrace('Cantidad Escalas: ' . $cantescalas);
		# Recorro las escalas y analizo en que río está y si corresponde una pasada por el Río de la Plata.
		my $primer_puerto = 1;
		my $calado_entrada = 0.00;
		#my $fondeo_entrada = 0.00;
		my $calado_salida = 0.00;
		#my $fondeo_salida = 0.00;
		
		
		if ( $costa_inicio eq 'R' or $costa_inicio eq 'Z')
		{
		
			for (my $x_escala=1; $x_escala<=$cantescalas; $x_escala++)
			{
				if ( $primer_puerto && $escalas->[$x_escala]{'costa'} eq 'PAR')
				{
					$calado_entrada = $escalas->[$x_escala]{'arrival_draft'};
					#$fondeo_entrada = $escalas->[$x_escala]{'fondeo'};
					
					$primer_puerto = 0;
				}
				if (  $escalas->[$x_escala]{'costa'} eq 'PAR')
				{
					$calado_salida = $escalas->[$x_escala]{'sailing_draft'};
					#$fondeo_salida = $escalas->[$x_escala]{'fondeo'};
				}
			} ###fin for	
		 ## fin arranca en el rio de la plata.

			
			my $coeficiente_fiscal = $buque->getProperty('coeficiente_fiscal');	
				
			if ( $coeficiente_fiscal < 65 )
				{ $coeficiente_fiscal = 65; }

		

		$object->setTrace('River Plate pilotage RECA TO ARZOC (IN)<br>');
		$object->setTrace('Fiscal Coeficient: ' . $coeficiente_fiscal);
		$object->setTrace('Kilometers: ' . $object->getParametroPrecio('DISTANCE_SURCHARGE_RIODELAPLATA'));
		$object->setTrace('Ship\'s Draft: ' . $calado_entrada);
		
		 
			# Calculo entrada
			##$object->setTrace('*Calado_entrada--> ' . $calado_entrada );
			$tarifa_total = $tarifa_total + $object->movimentoRPL($coeficiente_fiscal, $calado_entrada);  
			
			
		$object->setTrace('River Plate pilotage ARZOC TO RECA (OUT)<br>');
		$object->setTrace('Fiscal Coeficient: ' . $coeficiente_fiscal);
		$object->setTrace('Kilometers: ' . $object->getParametroPrecio('DISTANCE_SURCHARGE_RIODELAPLATA'));
		$object->setTrace('Ship\'s Draft: ' . $calado_salida);
		
		# Calculo salida
			##$object->setTrace('*calado_salida--> ' . $calado_salida );
			$tarifa_total = $tarifa_total + $object->movimentoRPL($coeficiente_fiscal, $calado_salida);  			

		} ## fin for pasadas...
		##$object->setTrace('*==============================* ');
		$object->setTrace('Tarifa total: ' . $tarifa_total);
		##$object->setTrace('*==============================* ');
		
		#### Analizo acuerdo comercial #####
		my $tarifa_bruta = $tarifa_total;
		$Std::Config::debugging_digikol->ShowOnDebug('ID_REGLA COMERCIAL  --> : ' . $regla . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('FORMA CALCULO  --> : ' . $reglaaux->getProperty('formula_calculo') . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('VALOR COMERCIAL  --> : ' . $reglaaux->getProperty('valor1') . '<br>');
		
		if ( $regla ne 0 )
		{
			if ($reglaaux->getProperty('valor1') )
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa_total 			= $reglaaux->getProperty('valor1');
		
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa_total 			= $tarifa_total - ($tarifa_total * $reglaaux->getProperty('valor1')/100);
				}
			} else {
				$regla = 0;
			}	
				
		}
		
		my $queryst = "";
		$Std::Config::debugging_digikol->ShowOnDebug('ID_REGLA COMERCIAL  RIO DE LA PLATA --> : ' . $regla . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa_total . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('DESCUENTO --> : ' . $tarifa_bruta - $tarifa_total . '<br>');
		
		$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
		$Std::Config::debugging_digikol->ShowOnDebug(' <br> TRACE RIO DE LA PLATA <br> ' . $object->getProperty('traces') . ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');
		
		
		if ( $cantescalas > 0 and $id_operacion)
		{
			my $query      = Std::Query->new( $object->{'CONEXION'} );
			my $queryst = " SELECT 1 existe FROM isa_operaciones_items 
						WHERE id_operacion 	= " . $object->getProperty('id_operacion') . " 
						AND id_item 		= " 	. $object->getProperty('id_item');
			my $query_rec    = $query->queryrecord($queryst);
						
			if ($query_rec->{'existe'})
			{
				my $descuento = $tarifa_bruta - $tarifa_total;
				my $queryst = " UPDATE isa_operaciones_items SET 
								precio_unitario_cotiz = " 	. $tarifa_total . ", 
								precio_total_cotiz	= " 	. $tarifa_total . " , 
								precio_unitario_real= " 	. $tarifa_total . ",
								precio_total_real 	= " 	. $tarifa_total . ", 
								descuento_ac 		= "		. $descuento	. " , 
								precio_bruto_total 	= " 	. $tarifa_bruta . " 
							WHERE id_operacion 	= " 	. $object->getProperty('id_operacion');
				$queryst .= "	AND id_item 		= " 	. $object->getProperty('id_item');
				$Std::Config::debugging_digikol->ShowOnDebug('Actualizo el item de rio de la plata  : ' . $queryst . ' <br>');
				$query->ejecuta($queryst);
				$tarifa_total = 0;	
				
				$operacion->UpdateTrace($object->getProperty('id_operacion'),  $object->getProperty('id_item'), 1,  $tarifa_bruta, $trace);
				
			}	
		}	

		if ($tarifa_total == 0)
			{
				$object->setProperty('precio_total',		0);
				$object->setProperty('descuento_ac',		0);
				$object->setProperty('precio_bruto_total',	0);
				$object->setProperty('cant',				0);
				$object->setProperty('precio_unitario',		0);
				$object->setProperty('id_regla',		0);
				
			}
		else
			{
				$object->setProperty('precio_total',		$tarifa_total);
				$object->setProperty('descuento_ac',		$tarifa_bruta -  $tarifa_total);
				$object->setProperty('precio_bruto_total',	$tarifa_bruta);
				$object->setProperty('cant',			1);
				$object->setProperty('precio_unitario',	$tarifa_total);
				$object->setProperty('id_regla', $regla);
			}
		
	####}
	$trace = $object->setTrace('');
	$object->setProperty('trace_'.$object->getProperty('id_item'),	$trace);
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> TRACE RIO DE LA PLATA <br> ' . $object->getProperty('traces') . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');	
}

sub movimentoRPL { 

	my $object				= shift;
	my $coeficiente_fiscal	= shift;
	my $calado				= shift;
	###my $fondeo				= shift;


	### ===========================================================
	### === Inicializo los parámetros para el cálculo de los precios
	### ===========================================================
	my $fiscal_unit_tariff			= $object->getParametroPrecio('FISCAL_PILOTAJE_RIODELAPLATA');
	###my $fiscal_unit_fondeo			= $object->getParametroPrecio('FISCAL_FONDEO_RIODELAPLATA');
	my $distance_surcharge			= $object->getParametroPrecio('DISTANCE_SURCHARGE_RIODELAPLATA');
	###my $pilot_per_hour				= $object->getParametroPrecio('PILOT_PER_HOUR_RIODELAPLATA'); mmqt
	my $recalada_pilots_station		= $object->getParametroPrecio('RECALADA_PILOTS_STATION_RIODELAPLATA');
	my $coastal_additional_services	= $object->getParametroPrecio('COASTAL_ADDITIONAL_SERVICES_RIODELAPLATA');
	my $launch_at_common			= $object->getParametroPrecio('LAUNCH_AT_COMMON_ZONE_RIODELAPLATA');
	my $launch_at_recalada			= $object->getParametroPrecio('LAUNCH_AT_RECALADA_RIODELAPLATA');
	###my $cost_staying_recalada		= $object->getParametroPrecio('COST_OF_STAYING_AT_RECALADA_RIODELAPLATA'); mmqt
	my $land_transport_common		= $object->getParametroPrecio('LAND_TRANSPORT_TO_COMMON_RIODELAPLATA');
	###my $land_transport_buenos_aires	= $object->getParametroPrecio('LAND_TRANSPORT_TO_BSAS_RIODELAPLATA'); mmqt
	####my $land_transport_campana		= $object->getParametroPrecio('LAND_TRANSPORT_TO_CAMPANA_RIODELAPLATA'); mmqt
	my $costo_operativo				= $object->getParametroPrecio('OPERATIVE_COST_RIODELAPLATA');
	
	my $tarifa_basica 		= ($coeficiente_fiscal * $fiscal_unit_tariff);
	##$object->setTrace('BT [ Fiscal unit tariff * CF ]: ' . $tarifa_basica ) ;
	$object->setTrace('( usd 8.00000 * Vessel\'s Fiscal Coefficient * 2 pilots): ' . $tarifa_basica*2 ) ;
		
	my $pilot_positioning_porc	= 0;

	if    (($calado >= 0) && ($calado <= 28.00))
		{$pilot_positioning_porc = 0.0;}
	elsif (($calado > 28.01) && ($calado <= 30.00))
		{$pilot_positioning_porc = 0.075;}
	elsif (($calado > 30.01) && ($calado <= 32.00))
		{$pilot_positioning_porc = 0.15;}
	elsif (($calado > 32.01) && ($calado <= 34.00))
		{$pilot_positioning_porc = 0.225;}
	elsif (($calado > 34.00) )
		{$pilot_positioning_porc = 0.30;}
	else
		{
			$object->setError('Error de Calculo para Pilotaje Río de la Plata. Error al calcular Pilot Positioning.');
			return;
	}

	my $km12 		= ($distance_surcharge * 12);
	##$object->setTrace(' km*12 : ' . $km12);
	$object->setTrace('( usd 12.00000 * Nbr km travelled * 2 pilots): ' . $km12*2);
				
	my $draft_excess =($tarifa_basica + $km12) * $pilot_positioning_porc;
				
	my $tarifa_por_piloto = $tarifa_basica + $km12 + $land_transport_common + $recalada_pilots_station + $costo_operativo +
										$coastal_additional_services + $launch_at_common + $launch_at_recalada + $draft_excess;
				
				
	$object->setTrace('% Exceeding draft: ' 				. $draft_excess );			
	$object->setTrace('Connected services ( Transportation + Pilots boats ): ' 	.( $land_transport_common + $recalada_pilots_station  + $costo_operativo  + $coastal_additional_services  + $launch_at_common  + $launch_at_recalada ) * 2  );			
			
	##$object->setTrace('Traslado terrestre: ' 			. $land_transport_common );
	##$object->setTrace('Estadia: ' 					. $recalada_pilots_station );
	##$object->setTrace('Costo Operativo: ' 			. $costo_operativo );
	##$object->setTrace('Servicio Complementario: ' 	. $coastal_additional_services );
	##$object->setTrace('Lancha comun: ' 				. $launch_at_common );
	##$object->setTrace('Lancha recalada: ' 			. $launch_at_recalada );
	##$object->setTrace('Positioning percentage: ' 	. $pilot_positioning_porc);

	###$object->setTrace('Unidad Fiscal fondeo: ' 		. $fiscal_unit_fondeo);							
	##$object->setTrace('Total x Piloto : ' . $tarifa_por_piloto );
			
	my $cant_pilots = 2;	
			
	##$object->setTrace('Cantidad Pilotos: ' . $cant_pilots);
					
	my $tarifa_total = ($tarifa_por_piloto * $cant_pilots);
				
	## Dato de fondeo
	##my $tarifa_fondeo 		= ($coeficiente_fiscal * $fiscal_unit_fondeo * $fondeo);
	##$object->setTrace('Tarifa Fondeo: ' . $tarifa_fondeo);
				
	$object->setTrace('<br>Subtotal: ' . $tarifa_por_piloto * $cant_pilots.'<br>');
				
	### $tarifa_total += $tarifa_fondeo;	

	return $tarifa_total;
}

sub CalculoInmigrationExpenses{
	my $object 	= shift;

	if (!$object->getProperty('id_operacion'))
		{
			$object->setError('No se recibió el Número de la Operacion.');
			return;
		}

	my $operacion	= Ope::Operacion->new($object->getProperty('CONEXION'),$object->getProperty('id_operacion'));
	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),	$operacion->getProperty('id_buque'));

	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
		
    my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";

	$query_stmt  =  " SELECT op.id_puerto ";
	$query_stmt .=  " FROM isa_operaciones_puertos op ";
	$query_stmt .=  " WHERE op.id_operacion = '" . $object->getProperty('id_operacion') . "' ";
	$query_stmt .=  " ORDER BY op.fecha_entrada_programada , op.hora_entrada_programada ";

	my $query_rec    = $query->($query_stmt);

	$query->querymultiple($query_stmt);
	my $arreglopuertos	= $query->getfilas();
	my $cantpuertos   	= $query->getcantfilas();

    my $tarifa = "0";
    my $id_puerto = "";

	if ($cantpuertos) {
       $id_puerto = $arreglopuertos->[0]{'id_puerto'};
       $tarifa = $object->getParametroPrecio('INMIGRATION_EXPENSES_' . $id_puerto);
       if (!$tarifa) {
			$object->setError('No hay tarifa de Gastos de Inmigracion para el puerto: ' . $object->getProperty('id_puerto'));
			$tarifa = "0";
       }
    } else {
			$object->setError('No hay puertos definidos para la operacion: ' . $object->getProperty('id_operacion'));
    }

    # Calculo en base al Tonel de Registro Neto
    $Std::Config::debugging_digikol->ShowOnDebug('Parametro de precio Gasto Inimigracion para el puerto' . $id_puerto . ': '  . $tarifa . '<br>');

	$object->setProperty('precio_total',	$tarifa);
	$object->setProperty('cant',			1);
	$object->setProperty('precio_unitario',	$tarifa);
}

sub CalculoPilotajePuerto{
	my $object 	= shift;
	my $reglaaux	= shift;
	my $trace;	   
	
	my $regla = $reglaaux->getProperty('id_regla');
	my $cant = 2;
	

	if (!$object->getProperty('id_puerto')) {
			$object->setError('No se recibió el Número de Puerto.');
			return;
    }
    
	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),	$object->getProperty('id_buque'));
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
		
	$Std::Config::debugging_digikol->ShowOnDebug('TONEL BRUTO --> ' . $buque->getProperty('tonel_bruto') . '<br>');

    my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";

	$query_stmt =  " SELECT tipo_calculo ";
	$query_stmt .= " FROM isa_puertos ";
	$query_stmt .= " WHERE id_puerto = '" . $object->getProperty('id_puerto') . "' ";

	my $query_rec    = $query->queryrecord($query_stmt);
	my $tipo_calculo = $query_rec->{'tipo_calculo'};

    if (! $tipo_calculo )
		{
			$object->setError('No tiene cargado tipo de calculo para el pilotaje del puerto.');
			return;
		}
    my $tarifa = "";
    $object->setTrace('Tipo de Calculo por: ' . $tipo_calculo );
    if ( $tipo_calculo eq 'GRT') 
	{
        # Calculo en base al Tonel de Registro Neto
        $object->setTrace('Calculo Por Pilotage: ADM_CHARGE_GRT + ( %GRT_PORT * GRT): --> ' . 
											'ADMINISTRATIVE_CHARGE_GRT_' . $object->getProperty('id_puerto') 
										. ' + ' . '( ' .  
										$object->getParametroPrecio('PORC_GRT_PORT')  . '* ' .  $buque->getProperty('tonel_bruto') );
		
		##Si el puerto es nueva palmira aplico el calculo correspondiente, caso contrario, dejo el que ya estaba antes - LFS
		if ( $object->getProperty('id_puerto')  eq	$Ope::Config::puertos->{'NUEVA_PALMIRA'})
		{
			
			##El calculo se hace teniendo en cuenta la tabla isa_uru_pilotage_tarifas			
			##### ENTRADA

			#### Lancha de embarco y desembarco practico de puerto 
			my $tarifa_lancha_in = $object->getParametroPrecio('LAUNCH_AT_NUEVA_PALMIRA_NAVIOS_PILOT');
			my $tarifa_lancha_out = 0;
			##$object->setTrace('LANCHA DE EMBARCO DE PRACTICO EN PUERTO: ' . $tarifa_lancha  );

			#### Servicio de practicaje con columnas

			my $tonel = $buque->getProperty('tonel_bruto');
			my $bps =  $object->getParametroPrecio('POR_BPS_URUGUAY');

			#### Servicio de practicaje con columnas

			my $tarifa_a = 0.00;
			my $tarifa_b = 0.00;
			my $tarifa_f = 0.00;
			my $tarifa_h = 0.00;
			my $tarifa_j = 0.00;

			$query_stmt  =  " SELECT tons_desde, tons_hasta, a, b, f, h, j ";
			$query_stmt .= " FROM isa_uru_pilotage_tarifas ";
			$query_stmt .= " WHERE 1 = 1 ";
			$query_stmt .= "   AND tons_desde <=   " .  $tonel ;
			$query_stmt .= "   AND  tons_hasta 	>= " .  $tonel ;
			$Std::Config::debugging_digikol->ShowOnDebug('Consulta tonel bruto  --> ' . $query_stmt . '<br>');
			my $query_rec    	= $query->queryrecord($query_stmt);
			$tarifa_a = $query_rec->{'a'};		
			$tarifa_b = $query_rec->{'b'};
			$tarifa_f = $query_rec->{'f'};
			$tarifa_h = $query_rec->{'h'};
			$tarifa_j = $query_rec->{'j'};

			my $tarifa_h_total = 0.00;
			
			##Si la terminal es TGU aplico un 25% extra sobre la columna H
			if ( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_TGU'} )
			{
				$tarifa_h_total = $tarifa_h * 1.25;
			}else{
				$tarifa_h_total = $tarifa_h;
			}	
			#### Toma el 90% de la tarifa de la columna H y se le aplica el param de BPS

			my $tarifa_bpsH = $tarifa_h_total * 0.90 * $bps;

			#### Viatico 

			my $tarifa_viatico = $object->getParametroPrecio('VIATICO_URU');

			#### Toma el 50% de la tarifa de viatico y se le aplica el param de BPS

			my $tarifa_viatico_bps = $tarifa_viatico * 0.50 * $bps;

			#### Nominacion

			my $tarifa_nominacion = $object->getParametroPrecio('PILOT_NOMINATION_URUGUAY');

			#### Lancha de desembarco terminal Navios
			## Para las terminales de navios se usan dos lanchas para la entrada
			if ( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_NAVIOS_GRANOS'} || $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_NAVIOS_MINERAL'} )
			{
				$tarifa_lancha_in = $tarifa_lancha_in * 2;
				$tarifa_lancha_out = $object->getParametroPrecio('LAUNCH_AT_NUEVA_PALMIRA_NAVIOS_PILOT');

			}

			#### Resultado de ENTRADA

			
			my $tarifa_in = $tarifa_lancha_in + $tarifa_h_total + $tarifa_bpsH + $tarifa_viatico + $tarifa_viatico_bps + $tarifa_nominacion;

			#### Lancha de embarco practico de puerto + Servicio de practicaje columna F + BPS sobre la tarifa de la columna F

			my $tarifa_bpsF = $tarifa_f * 0.90 * $bps;

			my $tarifa_out = $tarifa_lancha_out + $tarifa_f + $tarifa_bpsF;

			$tarifa = $tarifa_in + $tarifa_out;
			##Si es una de las terminales de abajo se le resta 1720
			# if ( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_TGU'} ||
			 	# $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ANP'} ||
			 	# $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ONTUR'} )
			# {
				# my $tarifa_old = $tarifa;
				# $tarifa = $tarifa_old - 1720; 
			# }
		} else {
			## 
			if ( $buque->getProperty('tonel_bruto') > 10000)
			{
				$tarifa = $object->getParametroPrecio('ADMINISTRATIVE_CHARGE_GRT_' . $object->getProperty('id_puerto')) + 
										( $object->getParametroPrecio('PORC_GRT_PORT') * 1.5 * $buque->getProperty('tonel_bruto'));
			} else {
				$tarifa = $object->getParametroPrecio('ADMINISTRATIVE_CHARGE_GRT_' . $object->getProperty('id_puerto')) + 
										( $object->getParametroPrecio('PORC_GRT_PORT') * 1.5 * 10000 );
			}	
		
		$tarifa = $tarifa * $cant;

		}
		

    }
	elsif ( $tipo_calculo eq 'CF') {
        # Calculo en base al Coeficiente Fiscal
		
		my $coeficiente_fiscal = $buque->getProperty('coeficiente_fiscal');
			
		if ( $coeficiente_fiscal < 65 ) 
			{ $coeficiente_fiscal = 65; }
			
		my $arrival_draft = 0.00;
		my $sailing_draft = 0.00;
			
		if (!$object->getProperty('id_operacion'))
		{
			$arrival_draft = $object->getProperty('arrival_draft');
			$sailing_draft = $object->getProperty('sailing_draft');
			
		} else { 	
			$query_stmt  =  " SELECT arrival_draft, sailing_draft ";
			$query_stmt .= " FROM isa_operaciones_puertos ";
			$query_stmt .= " WHERE id_operacion = '" . $object->getProperty('id_operacion') . "' ";
			$query_stmt .= "  AND  id_puerto 	= '" . $object->getProperty('id_puerto') . "' ";
			$query_stmt .= "  AND  parada 		= '" . $object->getProperty('parada') . "' ";
			$Std::Config::debugging_digikol->ShowOnDebug('Puerto  --> ' . $query_stmt . '<br>');
			my $query_rec    	= $query->queryrecord($query_stmt);
			$arrival_draft 	= $query_rec->{'arrival_draft'};		
			$sailing_draft 	= $query_rec->{'sailing_draft'};				
		}
				
				
		
		if ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'BAHIA_BLANCA'})
		{
			##$object->setTrace('Parametro fiscal pilotaje cf port: ' . $object->getParametroPrecio('FISCAL_PILOTAJE_CF_PORT') );
			
			my $tarifa_bas = $coeficiente_fiscal * $object->getParametroPrecio('FISCAL_PILOTAJE_CF_PORT') + 
					  $coeficiente_fiscal * $object->getParametroPrecio('FISCAL_PILOTAJE_RIODELAPLATA') + 53 * 12;
					  
																							
			### draft
			my $draft_in =0.00;
			if ( $arrival_draft > 28 && $arrival_draft <=30){ 
				$draft_in = $tarifa_bas * 0.075; 
				$object->setTrace('Pilotaje in ( CF * 8UF + CF * 14UF + 53*12) * 7.5% Draft --> ' . $tarifa_bas );
			}elsif ( $arrival_draft > 30 ){ 
				$object->setTrace('Pilotaje in ( CF * 8UF + CF * 14UF + 53*12) * 15% Draft --> ' . $tarifa_bas );
				$draft_in = $tarifa_bas * 0.15; 
			}
			
			$object->setTrace('Launch services USD --> ' . $object->getParametroPrecio('LAUNCH_PILOTAJE_CF_PORT_BB') );

			my $tarifa_in = $tarifa_bas + $object->getParametroPrecio('LAUNCH_PILOTAJE_CF_PORT_BB') + $draft_in;
			$object->setTrace('Draft IN  --> '.$draft_in);
			$object->setTrace('Tarifa IN  --> ' . $tarifa_in );
			my $draft_out =0.00;
			if ( $sailing_draft > 28 && $sailing_draft <=30){
				$draft_out = $tarifa_bas * 0.075; 
				$object->setTrace('Pilotaje Out ( CF * 8UF + CF * 14UF + 53*12) * 7.5% Draft --> ' . $tarifa_bas );
			}elsif ( $sailing_draft > 30 ){
				$object->setTrace('Pilotaje Out ( CF * 8UF + CF * 14UF + 53*12) * 15% Draft --> ' . $tarifa_bas );
				$draft_out = $tarifa_bas * 0.15; 
			}
			
			$object->setTrace('Launch services USD --> ' . $object->getParametroPrecio('LAUNCH_PILOTAJE_CF_PORT_BB') );

				
			my $tarifa_out = $tarifa_bas + $object->getParametroPrecio('LAUNCH_PILOTAJE_CF_PORT_BB') + $draft_out;	
			$object->setTrace('Draft OUT  --> '.$draft_out);
			$object->setTrace('Tarifa OUT  --> ' . $tarifa_out );
			$tarifa = $tarifa_in + $tarifa_out;
			$cant = 1;		  
											
			
		
		}
		elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NECOCHEA'})
		{
					
			$object->setTrace('COEFICIENTE FISCAL -->  ' 		. $coeficiente_fiscal );
			$object->setTrace('UF (FISCAL_PILOTAJE_CF_PORT)  -->  ' 	. $object->getParametroPrecio('FISCAL_PILOTAJE_CF_PORT') );
			##$object->setTrace('LANCHA NECO  (LAUNCH_PILOTAJE_PORT_NEC) -->  ' 				. $object->getParametroPrecio('LAUNCH_PILOTAJE_PORT_NEC') );
			my $tarifa_bas = $coeficiente_fiscal * $object->getParametroPrecio('FISCAL_PILOTAJE_CF_PORT');
				
					  
																											   
			### draft
			my $draft_in =0.00;
			if ( $arrival_draft > 28 && $arrival_draft <=30)
				{ $draft_in = $tarifa_bas * 0.075; 
					$object->setTrace('Pilotaje In ( CF * 14UF ) * 7.5% --> ' . $tarifa_bas );
				}
			elsif ( $arrival_draft > 30 && $arrival_draft <=32)	
				{ $draft_in = $tarifa_bas * 0.15; 
					$object->setTrace('Pilotaje In ( CF * 14UF ) * 15%  --> ' . $tarifa_bas );
				}
			elsif ( $arrival_draft > 32 && $arrival_draft <=34)	
				{ $draft_in = $tarifa_bas * 0.225; 
					$object->setTrace('Pilotaje In ( CF * 14UF ) * 22.5%  --> ' . $tarifa_bas );
				}
			elsif ( $arrival_draft > 34)	
				{ $draft_in = $tarifa_bas * 0.3; 
					$object->setTrace('Pilotaje In ( CF * 14UF ) * 30%  --> ' . $tarifa_bas );
                }

			$object->setTrace('Launch services USD --> ' . $object->getParametroPrecio('LAUNCH_PILOTAJE_PORT_NEC') );
			$object->setTrace('Draft In  --> '.$draft_in);

			my $tarifa_in = $tarifa_bas + $object->getParametroPrecio('LAUNCH_PILOTAJE_PORT_NEC') + $draft_in;
			$object->setTrace('Tarifa  IN  --> ' . $tarifa_in );
			my $draft_out =0.00;
			if ( $sailing_draft > 28 && $sailing_draft <=30)
				{ $draft_out = $tarifa_bas * 0.075; 
					$object->setTrace('Pilotaje Out ( CF * 14UF ) * 7.5% --> ' . $tarifa_bas );
				}
			elsif ( $sailing_draft > 30 && $sailing_draft <=32)	
				{ $draft_out = $tarifa_bas * 0.15; 
					$object->setTrace('Pilotaje Out ( CF * 14UF ) * 15% --> ' . $tarifa_bas );
				}
			elsif ( $sailing_draft > 32 && $sailing_draft <=34)	
				{ $draft_out = $tarifa_bas * 0.225; 
					$object->setTrace('Pilotaje Out ( CF * 14UF ) * 22.5% --> ' . $tarifa_bas );
				}
			elsif ( $sailing_draft > 34)	
				{ $draft_out = $tarifa_bas * 0.3; 
					$object->setTrace('Pilotaje Out ( CF * 14UF ) * 30% --> ' . $tarifa_bas );
				}	
				
			$object->setTrace('Launch services USD --> ' . $object->getParametroPrecio('LAUNCH_PILOTAJE_PORT_NEC') );
			$object->setTrace('Draft Out  --> '.$draft_out);

			my $tarifa_out = $tarifa_bas + $object->getParametroPrecio('LAUNCH_PILOTAJE_PORT_NEC') + $draft_out;			
			$object->setTrace('Tarifa OUT  --> ' . $tarifa_out );
			$tarifa = $tarifa_in + $tarifa_out;
			$cant = 1;
		
		}
		elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO'} || 
				$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_TIMBUES'} ||
				$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_2ND_CHANNEL'} ||
				$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_NIDERA_NORTE'} ||
				$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'ROSARIO'} ||
				$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'ALVEAR'} ||
				$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'RAMALLO'} ||
				$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'VILLA_CONSTITUCION'} ||
				$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'GENERAL_LAGOS'} ||
				$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_NICOLAS'}
			)
		{
			
			
				
			### Hay que buscar el importe en la tabla isa_pilotaje_puerto_necochea en base a la LOA y al calado maximo.
			my $tarifa_bas =  $coeficiente_fiscal * $object->getParametroPrecio('FISCAL_PILOTAJE_CF_PORT');
																										  
			### draft
			my $draft_in =0.00;
			if ( $arrival_draft > 28 && $arrival_draft <=30)
				{ $draft_in = $tarifa_bas * 0.075; 
					$object->setTrace('Pilotaje in ( CF * UF) * 7.5% --> ' . $tarifa_bas );
				}
			elsif ( $arrival_draft > 30 && $arrival_draft <=32)	
				{ $draft_in = $tarifa_bas * 0.15; 
					$object->setTrace('Pilotaje in ( CF * UF) * 15% --> ' . $tarifa_bas );
				}
			elsif ( $arrival_draft > 32 && $arrival_draft <=34)	
				{ $draft_in = $tarifa_bas * 0.225; 
					$object->setTrace('Pilotaje in ( CF * UF) * 22.5% --> ' . $tarifa_bas );
				}
			elsif ( $arrival_draft > 34)	
				{ $draft_in = $tarifa_bas * 0.3; 
					$object->setTrace('Pilotaje in ( CF * UF) * 30% --> ' . $tarifa_bas );
				}

			$object->setTrace('Launch services USD --> ' . $object->getParametroPrecio('LAUNCH_PILOTAJE_CF_PORT') );
			$object->setTrace('Draft In  --> '.$draft_in);

			my $tarifa_in = $tarifa_bas + $object->getParametroPrecio('LAUNCH_PILOTAJE_CF_PORT') + $draft_in;
			$object->setTrace('Tarifa  IN  --> ' . $tarifa_in );
			my $draft_out =0.00;
			if ( $sailing_draft > 28 && $sailing_draft <=30)
				{ $draft_out = $tarifa_bas * 0.075; 
					$object->setTrace('Pilotaje Out ( CF * UF) * 7.5% --> ' . $tarifa_bas );
				}
			elsif ( $sailing_draft > 30 && $sailing_draft <=32)	
				{ $draft_out = $tarifa_bas * 0.15; 
					$object->setTrace('Pilotaje Out ( CF * UF) * 15% --> ' . $tarifa_bas );
				}
			elsif ( $sailing_draft > 32 && $sailing_draft <=34)	
				{ $draft_out = $tarifa_bas * 0.225; 
					$object->setTrace('Pilotaje Out ( CF * UF) * 22.5% --> ' . $tarifa_bas );
				}
			elsif ( $sailing_draft > 34)	
				{ $draft_out = $tarifa_bas * 0.3; 
					$object->setTrace('Pilotaje Out ( CF * UF) * 30% --> ' . $tarifa_bas );
				}	
						
			$object->setTrace('Launch services USD --> ' . $object->getParametroPrecio('LAUNCH_PILOTAJE_CF_PORT') );
			$object->setTrace('Draft Out  --> '.$draft_out);

			my $tarifa_out = $tarifa_bas + $object->getParametroPrecio('LAUNCH_PILOTAJE_CF_PORT') + $draft_out;			
			$object->setTrace('Tarifa OUT  --> ' . $tarifa_out );
			$tarifa = $tarifa_in + $tarifa_out;
			$cant = 1;
			
		
		}
		else {
		
			$object->setTrace('Parametro fiscal pilotaje cf port: ' . $object->getParametroPrecio('FISCAL_PILOTAJE_CF_PORT') );
			$object->setTrace('Parametro SGSEP code for cf port: ' . $object->getParametroPrecio('SGSEP_CODE_CF_PORT') );
			$tarifa = $buque->getProperty('coeficiente_fiscal') * $object->getParametroPrecio('FISCAL_PILOTAJE_CF_PORT') + 
											$object->getParametroPrecio('ADMINISTRATIVE_CHARGE_CF_PORT');
			$tarifa = $tarifa + $object->getParametroPrecio('SGSEP_CODE_CF_PORT');
		}
    }
    
	$object->setTrace('Tarifa Port Pilotage --> ' . $tarifa );
	#### Analizo acuerdo comercial #####
	
	my $tarifa_bruta = $tarifa;
	my $tarifa_total = $tarifa_bruta;
	
	if ( $regla ne 0 )
		{
			if ($reglaaux->getProperty('valor1') )
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa_total 			= $reglaaux->getProperty('valor1');
		
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa_total 			= $tarifa_total - ($tarifa_total * $reglaaux->getProperty('valor1')/100);
				}
			} else {
				$regla = 0;
			}	
				
		}
		
	$trace = $object->setTrace('');

	##$object->setProperty('trace_'.$object->getProperty('id_item'),		$trace);							
	
	$Std::Config::debugging_digikol->ShowOnDebug('ID REGLA --> : ' . $regla . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa_total . '<br>');
		
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> TRACE PORT PILOTAGE  <br> ' . $object->getProperty('traces') . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');


	if ($tarifa_total == 0)
	{
		$object->setProperty('precio_total',		0);
		$object->setProperty('descuento_ac',		0);
		$object->setProperty('precio_bruto_total',	0);
		$object->setProperty('cant',				0);
		$object->setProperty('precio_unitario',		0);
		$object->setProperty('id_regla',		0);
	}
	else
	{
		$object->setProperty('precio_total',		$tarifa_total);
		$object->setProperty('descuento_ac',		$tarifa_bruta - $tarifa_total );
		$object->setProperty('precio_bruto_total',	$tarifa_bruta);
		$object->setProperty('cant',			$cant);
		$object->setProperty('precio_unitario',	$tarifa);
		$object->setProperty('id_regla',		$regla);
	}
		
}


sub CalculoPilotajeParana{
	my $object 	= shift;
	my $reglaaux = shift;

	my $escalas;
	my $cantescalas=1;
	my $regla	= $reglaaux->getProperty('id_regla');
	my $tramos	= "";
	my $lin_rec;
	my $operacion;

	my $trace;	   
	
	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
		
	if (!$object->getProperty('id_operacion'))
	{
			#### Verifico si entra por cálculo manual de sección individual
			##$object->setTrace("####   Entro por Calculos ###### ");
			##$object->setTrace("Arrival draft : " . $object->getProperty('arrival_draft'));
			##$object->setTrace("Sailing draft : " . ###$object->getProperty('sailing_draft'));
			
			if (!$object->getProperty('puerto_desde'))
				{
					$object->setError('No se recibió el Número de la Operacion o los datos de las secciones.');
					return;
				}
			else
				{
				
				 $escalas->[$cantescalas]{'costa_desde'}		= $object->getProperty('costa_desde');
				 $escalas->[$cantescalas]{'id_puerto_desde'}	= $object->getProperty('puerto_desde');
				}

			if (!$object->getProperty('puerto_hasta'))
				{
					$object->setError('No se recibió el Número de la Operacion o los datos de las secciones.');
					return;
				}
			else
				{
				
				 $escalas->[$cantescalas]{'costa_hasta'}		= $object->getProperty('costa_hasta');
				 $escalas->[$cantescalas]{'id_puerto_hasta'}	= $object->getProperty('puerto_hasta');
				 $escalas->[$cantescalas]{'arrival_draft'} 		= $object->getProperty('arrival_draft');
				 $escalas->[$cantescalas]{'sailing_draft'} 		= $object->getProperty('sailing_draft');
				}
	}
	else
		{
			$operacion	= Ope::Operacion->new($object->getProperty('CONEXION'),$object->getProperty('id_operacion'));

			
			### ME FIJO SI YA SE CALCULO PRACTICAJE PARANA Y SACO LAS PARADAS YA CALCULADAS QUE SEAN SOBRE EL PARANA
			## Me fijo que ya no tenga cargado otro de los items especificados
			$Std::Config::debugging_digikol->ShowOnDebug('PARADA PARANA --> : ' . $object->getProperty('parada') . ' <br>');
			my $parada_anterior = $object->getProperty('parada') -1;
			my  $txtconsulta  = " SELECT ioi.parada, iop.id_puerto, ip.costa , iop.arrival_draft, iop.sailing_draft ";
			$txtconsulta .= "   FROM isa_operaciones_items ioi, isa_operaciones_puertos iop, isa_puertos ip ";
			$txtconsulta .= "  WHERE ioi.id_operacion 	= " . $object->getProperty('id_operacion');
			$txtconsulta .= "    AND ioi.id_item 		= " . $Ope::Config::items_especiales->{'PILOTAJE_RIO_PARANA'};
			$txtconsulta .= "    AND ioi.id_operacion	=  iop.id_operacion " ;
			$txtconsulta .= "    AND ioi.parada 		=  iop.parada " ;
			$txtconsulta .= "    AND iop.id_puerto  	=  ip.id_puerto " ;
			$txtconsulta .= "    AND ip.costa 			= 'PAR' " ;
			$txtconsulta .= "    AND ioi.parada			= " . $parada_anterior ;
			$Std::Config::debugging_digikol->ShowOnDebug('Busco el item previamente cargado. : ' . $txtconsulta . ' <br>');
			my $query		= Std::Query->new($object->{'CONEXION'});
			$lin_rec       = $query->queryrecord($txtconsulta);

			#
			# Obtengo datos de las costas que atraviesa la operación
			#

			# Si la operación inicia en recalada o en zona común empieza en el Río de la Plata
			if ( $lin_rec->{'parada'} )
			{
				### la seccion desde es la del puerto. 
				$escalas->[$cantescalas]{'id_puerto_desde'}	= $lin_rec->{'id_puerto'};
				$escalas->[$cantescalas]{'costa_desde'}		= $lin_rec->{'costa'};
				
				$tramos	= 'in';
				
			} else 
			{
				if (($operacion->getProperty('inicio') eq "R") || ($operacion->getProperty('inicio') eq "Z"))
					{
					 $escalas->[$cantescalas]{'costa_desde'}				="PLA";
					 $escalas->[$cantescalas]{'id_puerto_desde'}	=$Ope::Config::puertos->{'COMMON_ZONE'};
					}
			}		

			#
			# Recorro cada una de las paradas de la operación
			#
			my $queryst="";
			$queryst.=" SELECT ";
			$queryst.=" 	isa_puertos.id_puerto, ";
			$queryst.=" 	isa_puertos.toll_section, ";
			$queryst.=" 	isa_puertos.costa, ";
			$queryst.=" 	isa_operaciones_puertos.arrival_draft, ";
			$queryst.=" 	isa_operaciones_puertos.sailing_draft, ";
			$queryst.=" 	isa_operaciones_puertos.parada ";
			$queryst.=" FROM isa_operaciones_puertos, isa_puertos ";
			$queryst.=" WHERE isa_operaciones_puertos.id_puerto	= isa_puertos.id_puerto ";
			$queryst.="  AND id_operacion = " . $object->getProperty('id_operacion');
			if ( $lin_rec->{'parada'} )
				 { $queryst.="  AND parada not in (  " .$lin_rec->{'parada'} . " ) " ;}
			$queryst.="  AND id_estado			= 'OK' ";
			$queryst.="  ORDER BY fecha_entrada_programada; ";
			$Std::Config::debugging_digikol->ShowOnDebug(' Consulta -->' . $queryst );
			my $querypuertos= Std::Query->new($object->{'CONEXION'});
			$querypuertos->querymultiple($queryst);
			my $arreglopuertos	= $querypuertos->getfilas();
			my $cantpuertos   	= $querypuertos->getcantfilas();

			my $calado_final="";
			my $flag = 0;
		    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
			 {
			 	$escalas->[$cantescalas]{'costa_hasta'}			= $arreglopuertos->[$x_puertos]{'costa'};
				$escalas->[$cantescalas]{'id_puerto_hasta'}		= $arreglopuertos->[$x_puertos]{'id_puerto'};
				if ( !$lin_rec->{'parada'} )
				{
					$escalas->[$cantescalas]{'arrival_draft'}		= $arreglopuertos->[$x_puertos]{'arrival_draft'};
					
				}
				else
				{
					if (!$flag)
					{
						$escalas->[$cantescalas]{'arrival_draft'}	= $lin_rec->{'sailing_draft'};
						$flag = 1;
					} else {
						$escalas->[$cantescalas]{'arrival_draft'}	= $arreglopuertos->[$x_puertos]{'arrival_draft'};
					}
				}	
				 	
				$escalas->[$cantescalas]{'sailing_draft'}		= $arreglopuertos->[$x_puertos]{'sailing_draft'};
			 }

			
	}

	my $tarifa_total	 		= 0;
	my $tarifa_descuento_total 	= 0;

	### ===========================================================
	### === Inicializo los parámetros para el cálculo de los precios
	### ===========================================================
	
	my $coeficiente_fiscal = $buque->getProperty('coeficiente_fiscal') ;
	
	
	my $fiscal_unit				= $object->getParametroPrecio('FISCAL_PILOTAJE_RIOPARANA');
	my $fiscal_unit_parana_dist	= $object->getParametroPrecio('FISCAL_UNIT_RIOPARANA');
	my $codigo_sgsep 			= $object->getParametroPrecio('SGSEP_CODE_RIOPARANA');
	my $launch_services			= $object->getParametroPrecio('CONNECTED_SERVICES_RIOPARANA');
	
	
	my $tarifa_descuento 	= 0.0;
	my $tarifa_servicio 	= 0.0;
	my $tarifa_final 		= 0.0;
	my $ultimo_draft		= 0.0;
	my $ultimo_puerto		= "";
	
	# Recorro los tramos y analizo si corresponde una pasada por el Río de la Paraná.
	for (my $x_escala=1; $x_escala<=$cantescalas; $x_escala++)
	{
			my $costa_hasta	 	= $escalas->[$x_escala]{'costa_desde'};
			my $costa_desde		= $escalas->[$x_escala]{'costa_hasta'};
			
			
			
			
			my $puerto_hasta	= $escalas->[$x_escala]{'id_puerto_hasta'};
			my $puerto_desde	= $escalas->[$x_escala]{'id_puerto_desde'};
			my $sailing_draft 	= $escalas->[$x_escala]{'sailing_draft'};
			my $arrival_draft 	= $escalas->[$x_escala]{'arrival_draft'};
			##my $parada_ope		= $escalas->[$x_escala]{'parada'};
			
						
		






		# Verifico si paso por el río paraná
			if (($costa_desde eq "PAR") || ($costa_hasta eq "PAR"))
			{
					### Me fijo que canal usar en base al calado de entrada y salida del puerto.
				if ( $puerto_desde eq $puerto_hasta )
				{
						$tarifa_total = 0;
						$ultimo_draft = $sailing_draft;
						last
				}
				else
				{
					my $lin_rec2;
					if ( $object->getProperty('id_operacion') )
					{
						#### Verifico que la parada no esté calculada ya
						###$Std::Config::debugging_digikol->ShowOnDebug('PARADA PARANA  2 --> : ' . $parada_ope . ' <br>');
						#### ME fijo que existe aunque sea un pilotaje de esta forma modifico ese calculo.
						my  $txtconsulta  = " SELECT ioi.parada, iop.id_puerto, ip.costa , iop.arrival_draft, iop.sailing_draft ";
						$txtconsulta .= "   FROM isa_operaciones_items ioi, isa_operaciones_puertos iop, isa_puertos ip ";
						$txtconsulta .= "  WHERE ioi.id_operacion 	= " . $object->getProperty('id_operacion');
						$txtconsulta .= "    AND ioi.id_item 		= " . $Ope::Config::items_especiales->{'PILOTAJE_RIO_PARANA'};
						$txtconsulta .= "    AND ioi.id_operacion	=  iop.id_operacion " ;
						$txtconsulta .= "    AND ioi.parada 		=  iop.parada " ;
						$txtconsulta .= "    AND iop.id_puerto  	=  ip.id_puerto " ;
						$txtconsulta .= "    AND ip.costa 			= 'PAR' " ;
					
						$Std::Config::debugging_digikol->ShowOnDebug('Busco si el item fue calculado para esta parada. : ' . $txtconsulta . ' <br>');
						my $query		= Std::Query->new($object->{'CONEXION'});
						my $lin_rec2       = $query->queryrecord($txtconsulta);
					}	
					
					if ( !$lin_rec2->{'parada'} )
					{
						
						($tarifa_descuento, $tarifa_servicio, $tarifa_final ) = 
														$object->tarifaParanaTramo(	$coeficiente_fiscal, 
																					$puerto_desde, 
																					$puerto_hasta,
																					$tramos, 
																					$arrival_draft, 
																					$sailing_draft,
																					$fiscal_unit,
																					$fiscal_unit_parana_dist,
																					$codigo_sgsep,
																					$launch_services,
																					$regla,
																					$reglaaux);
						
						$object->setTrace('Tarifa total: ' . $tarifa_final);
						##$object->setTrace('Valor Acuerdo Comercial -->  : ' . $reglaaux->getProperty('valor1') . '<br>');
						##$object->setTrace('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa_servicio . '<br>');
					}		
							
							
				} ### Que no sean el mismo puerto

			}  ## Condición si el puerto no es del parana.
			##$object->setTrace('Draft de salida : ' . $ultimo_draft);
			$ultimo_draft = $sailing_draft;
			$ultimo_puerto = $puerto_hasta;
			$tarifa_total += $tarifa_final;
			$tarifa_descuento_total += $tarifa_descuento;
			
		
	} ## for de escalas
	## $object->setTrace('*=========================*');
	##$object->setTrace('Tarifa Rio Parana Pilotage : ' . $tarifa_total );	
	##$object->setTrace('		Descuento realizado   : ' . $tarifa_descuento_total );	
	##$object->setTrace('*=========================*');
	 
	

	if ($tarifa_total == 0)
		{
			$object->setProperty('precio_total',	0);
			$object->setProperty('descuento_ac',	0);
			$object->setProperty('precio_bruto_total',	0);
			$object->setProperty('cant',			0);
			$object->setProperty('precio_unitario',	0);
			$object->setProperty('id_regla',	0);
		}
	else
		{
			$object->setProperty('precio_total',	$tarifa_total - $tarifa_descuento_total);
			$object->setProperty('descuento_ac',	$tarifa_descuento_total);
			$object->setProperty('precio_bruto_total',	$tarifa_total);
			$object->setProperty('cant',			1);
			$object->setProperty('precio_unitario', $tarifa_total - $tarifa_descuento_total);
			$object->setProperty('id_regla',	$regla);
		}
		
	#### Actualizo el tramo anterior
	if ( $lin_rec->{'parada'} )
	{
		#### recalculo el item para la parada 1 
			
		
		($tarifa_descuento, $tarifa_servicio, $tarifa_final ) = 
														$object->tarifaParanaTramo(	$coeficiente_fiscal, 
																					'ARZOC', 
																					$lin_rec->{'id_puerto'},
																					'', 
																					$lin_rec->{'arrival_draft'}, 
																					$ultimo_draft,
																					$fiscal_unit,
																					$fiscal_unit_parana_dist,
																					$codigo_sgsep,
																					$launch_services,
																					$regla,
																					$reglaaux, 
																					$ultimo_puerto);
																					
	##	$object->setTrace(' Luego de actualizar parada -> Tarifa servicio: ' 	. $tarifa_servicio);	
	##	$object->setTrace(' Luego de actualizar parada -> Tarifa descuento: ' 	. $tarifa_descuento);	
	##	$object->setTrace(' Luego de actualizar parada -> Tarifa final: ' 		. $tarifa_final);			
																						
		###### Modifico la parada 1 
		if ( $operacion->getProperty('id_estado_actual') eq 'BO')
		{
			
			my $txtconsulta  = " UPDATE isa_operaciones_items
									SET precio_unitario_cotiz 	=  " .  $tarifa_servicio . ", 
										precio_total_cotiz		=  " .  $tarifa_servicio . ",
										precio_unitario_real	=  " .  $tarifa_servicio . ",
										precio_total_real		=  " .  $tarifa_servicio . ",
										descuento_ac			=  " . $tarifa_descuento . " ,
										precio_bruto_total		=  " . $tarifa_final . "
								  WHERE id_operacion 		= " . $object->getProperty('id_operacion');
				$txtconsulta .= " 	AND id_item				= " . $Ope::Config::items_especiales->{'PILOTAJE_RIO_PARANA'};
				$txtconsulta .= " 	AND parada				= " . $lin_rec->{'parada'};
				my $query	= Std::Query->new($object->{'CONEXION'});
		#		$object->setTrace(' Actualizo el item de Parana Practicaje : ' . $txtconsulta . ' <br>');
				$query->ejecuta($txtconsulta);	
				
		$operacion->UpdateTrace($object->getProperty('id_operacion'),  $Ope::Config::items_especiales->{'PILOTAJE_RIO_PARANA'}, 1,  $tarifa_final, '<br>The rate has been recalculated due to a new port added to the operation.<br><br>'.$object->getProperty('updateTraceParana').' = '.$tarifa_final.' <br><br>New rate: '.$tarifa_final.' ');

		##		$object->setTrace(' Actualice!!!!! <br>');
			
		}				
		
	}	
		$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
		$Std::Config::debugging_digikol->ShowOnDebug(' <br> PILOTAJE PARANA <br> ' . $object->getProperty('traces') . ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');
		
	$trace = $object->setTrace('');
	$object->setProperty('trace_'.$object->getProperty('id_item'),		$trace);																	  
}


sub  tarifaParanaTramo 
{

	my $object					= shift;
	my $coeficiente_fiscal 		= shift;
	my $puerto_desde			= shift;
	my $puerto_hasta			= shift;
	my $tramos					= shift;
	my $arrival_draft			= shift;
	my $sailing_draft			= shift;
	my $fiscal_unit				= shift;
	my $fiscal_unit_parana_dist	= shift;
	my $codigo_sgsep			= shift;
	my $launch_services			= shift;
	my $regla					= shift;
	my $reglaaux				= shift;
	my $ultimo_puerto			= shift;
	
		
		
	# $Std::Config::debugging_digikol->ShowOnDebug('** --------------------------------------------------------------------------- ** <br>');		
	# $Std::Config::debugging_digikol->ShowOnDebug('PUERTO DESDE 	: ' 		. $puerto_desde . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('PUERTO HASTA 				: ' . $puerto_hasta . '<br>');	
		
	# $Std::Config::debugging_digikol->ShowOnDebug('ARRIVAL DRAFT PRIMER PUERTO 	: ' . $arrival_draft . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('SAILING DRAFT 				: ' . $sailing_draft . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('CF 							: '	. $coeficiente_fiscal . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('UF							: ' . $fiscal_unit . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('UF Parana 					: ' . $fiscal_unit_parana_dist . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('COD SEG 						: ' . $codigo_sgsep . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('LAUNCH						: ' . $launch_services . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('REGLA 						: ' . $regla . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('ULTIMO PUERTO 				: ' . $ultimo_puerto . '<br>');	
	# $Std::Config::debugging_digikol->ShowOnDebug('** --------------------------------------------------------------------------- ** <br>');	
	
	my $tarifa 				= 0.00;
	my $tarifa_servicio 	= 0.00;
	my $tarifa_descuento	= 0.00;
	
	
	# Calculo la tarifa base del tramo
	if ( $coeficiente_fiscal < 65 )
		{ $coeficiente_fiscal= 65;}	
					
	# Obtengo distancia entre los puertos
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "SELECT * ";
	$query_stmt .= " FROM isa_distancias ";
	$query_stmt .= " WHERE puerto_desde = '" . $puerto_desde . "' ";
	$query_stmt .= "   AND puerto_hasta = '" . $puerto_hasta . "' ";
	#$Std::Config::debugging_digikol->ShowOnDebug('consulta de distancias : ' . $query_stmt  . '<br>');	
	#$object->setTrace('#### -------- consulta de distancias : ' . $query_stmt );
	my $query_rec 			= $query->queryrecord($query_stmt);
	my $distancia_mitre 	= $query_rec->{'dist_parana'};
	my $distancia_garcia 	= $query_rec->{'dist_parana_garcia'};
	my $distancia 			= 0;
	my $recorrido_in		= 0.0;
	my $recorrido_out 		= 0.0;
	my $draft_in			= 0.0;
	my $draft_out			= 0.0;
					
	if ( $arrival_draft < 33.98819
				&&   $puerto_desde ne $Ope::Config::puertos->{'CAMPANA'}
				&& 	 $puerto_desde ne $Ope::Config::puertos->{'ESCOBAR'}
				&&   $puerto_desde ne $Ope::Config::puertos->{'LIMA'} 
				&&   $puerto_desde ne $Ope::Config::puertos->{'PALMAS'} 
				&&   $puerto_desde ne $Ope::Config::puertos->{'ZARATE'} 
				&& 	 $puerto_hasta ne $Ope::Config::puertos->{'CAMPANA'}
				&& 	 $puerto_hasta ne $Ope::Config::puertos->{'ESCOBAR'}
				&&   $puerto_hasta ne $Ope::Config::puertos->{'LIMA'}
				&&   $puerto_hasta ne $Ope::Config::puertos->{'PALMAS'}
				&&   $puerto_hasta ne $Ope::Config::puertos->{'ZARATE'} 
		)    
	{
			$distancia = $distancia_garcia;
			
			$Std::Config::debugging_digikol->ShowOnDebug('DISTANCIA X GARCIA : ' . $distancia  . '<br>');	
			#$object->setTrace('#### --------DISTANCIA X GARCIA : ' . $distancia );
	} else {
			$distancia = $distancia_mitre;	
			$Std::Config::debugging_digikol->ShowOnDebug('DISTANCIA X MITRE: ' . $distancia  . '<br>');	
			#$object->setTrace('#### --------DISTANCIA X MITRE: ' . $distancia );				
	}	
						
	if (!$ultimo_puerto){
		$object->setTrace('River Parana pilotage '.$puerto_desde.' to '.$puerto_hasta.' (IN)');
		$object->setTrace('Fiscal Coeficient: ' . $coeficiente_fiscal );	
		$object->setTrace('Kilometers: ' . $distancia );																		 
	}																	 
		if ($distancia eq "")
	{
		$object->setError('No se encontró la distancia en el paraná entre los puertos' . $puerto_desde . ' y ' . $puerto_hasta);
		return;
	}
	##$object->setTrace(' ======== ======== br>');
						
	if ( $distancia <= 17 )
	{
		$tarifa = 0;
	} else 
	{
	
		##$object->setTrace('distancia subida  --> : ' . $distancia . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('distancia subida  --> : ' . $distancia  . '<br>');
						
		if ( !$tramos || $tramos eq 'in')
		{
												  
			($recorrido_in, $draft_in) = $object->PilotajeParanaxCanal( $puerto_desde, $puerto_hasta,
																			$fiscal_unit,  $fiscal_unit_parana_dist,
																			$coeficiente_fiscal, $codigo_sgsep, 
																			$launch_services, $arrival_draft, $distancia, $ultimo_puerto);
			
		}
		##$object->setTrace('RECORRIDO IDA  --> : ' . $recorrido_in + $draft_in . '<br>');
	
		##$object->setTrace('Kilometers: ' . $distancia );										  
				
		# Obtengo distancia entre los puertos
		if ( $ultimo_puerto ) 
		{ 
			my $query      = Std::Query->new( $object->{'CONEXION'} );
			my $query_stmt = "";
			$query_stmt = "SELECT * ";
			$query_stmt .= " FROM isa_distancias ";
			$query_stmt .= " WHERE puerto_desde = '" . $ultimo_puerto . "' ";
			$query_stmt .= "   AND puerto_hasta = '" . $puerto_desde . "' ";
			###$Std::Config::debugging_digikol->ShowOnDebug('consulta de distancias : ' . $query_stmt  . '<br>');	
			####$object->setTrace('#### -------- consulta de distancias : ' . $query_stmt );
			my $query_rec 			= $query->queryrecord($query_stmt);
			$distancia_mitre 	= $query_rec->{'dist_parana'};
			$distancia_garcia 	= $query_rec->{'dist_parana_garcia'};		
		}				
		# if ( $sailing_draft < 31.98819  
				# && 	 $puerto_hasta ne $Ope::Config::puertos->{'CAMPANA'}
				# && 	 $puerto_hasta ne $Ope::Config::puertos->{'ESCOBAR'}
				# &&   $puerto_hasta ne $Ope::Config::puertos->{'LIMA'}
				# &&   $puerto_hasta ne $Ope::Config::puertos->{'PALMAS'}
				# &&   $puerto_hasta ne $Ope::Config::puertos->{'ZARATE'} 
				# &&   $puerto_desde ne $Ope::Config::puertos->{'CAMPANA'}
				# && 	 $puerto_desde ne $Ope::Config::puertos->{'ESCOBAR'}
				# &&   $puerto_desde ne $Ope::Config::puertos->{'LIMA'} 
				# &&   $puerto_desde ne $Ope::Config::puertos->{'PALMAS'} 
				# &&   $puerto_desde ne $Ope::Config::puertos->{'ZARATE'} 
			# )    
		# {
			# $distancia = $distancia_garcia;
		# } else {
			$distancia = $distancia_mitre;
		##}
						
		###$object->setTrace('distancia bajada   --> : ' . $distancia . '<br>');
		###$Std::Config::debugging_digikol->ShowOnDebug('distancia subida  --> : ' . $distancia  . '<br>');
		
		# $object->setTrace(' ');	

		# $object->setTrace('River Parana pilotage  '.$puerto_hasta.' to '.$puerto_desde.' (OUT)');
		# $object->setTrace('Fiscal Coeficient: ' . $coeficiente_fiscal );			
		# $object->setTrace('Kilometers: ' . $distancia );
		if ( !$tramos || $tramos eq 'out')
		{
			if (!$ultimo_puerto){
				$object->setTrace(' ');	
	
				$object->setTrace('River Parana pilotage  '.$puerto_hasta.' to '.$puerto_desde.' (OUT)');
				$object->setTrace('Fiscal Coeficient: ' . $coeficiente_fiscal );			
				$object->setTrace('Kilometers: ' . $distancia );
			}			
			($recorrido_out, $draft_out ) = $object->PilotajeParanaxCanal( $puerto_desde, $puerto_hasta,
																$fiscal_unit,  $fiscal_unit_parana_dist,
																$coeficiente_fiscal, $codigo_sgsep, 
																$launch_services, $sailing_draft, $distancia, $ultimo_puerto);
							
			
		}
														
		##$object->setTrace('  RECORRIDO VUELTA  --> : ' . $recorrido_out + $draft_out . '<br>');
		
		if ($ultimo_puerto){
			$object->setProperty("updateTraceParana", "Recorrido in: ".$recorrido_in." + Recorrrido out: ".$recorrido_out." + Draft in: ".$draft_in." + Draft out: ".$draft_out." ");
		}
		$tarifa = ( $recorrido_in + $recorrido_out + $draft_in + $draft_out);
						
		###$object->setTrace('Tarifa  TRAMO --> ' . $tarifa);
						
		#### Analizo acuerdo comercial #####
								
		if ( $regla ne 0 )
		{
			if ($reglaaux->getProperty('valor1') )
			{
				if (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
				
					##$object->setTrace('Porcentaje !!!!!!!!!!!!!!!!: ' . $tarifa);
					$tarifa_descuento =  ($recorrido_in + $draft_in + $recorrido_out + $draft_out) * $reglaaux->getProperty('valor1')/100;
					$tarifa_servicio =  $tarifa - $tarifa_descuento;
				}
			} else {
					$regla = 0;
					$tarifa_servicio = $tarifa;
					
			}	
										
		} 
		else {
			$tarifa_servicio = $tarifa;
		}	
		##$object->setTrace('Valor Acuerdo Comercial -->  : ' . $reglaaux->getProperty('valor1') . '<br>');
		##$object->setTrace('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa_servicio . '<br>');
	
	}
	##$object->setTrace('TARIFA DESCUENTO!!!!!	 --> : ' . $tarifa_descuento . '<br>');
	##$object->setTrace('TARIFA SERVICIO !!!!!     --> : ' . $tarifa_servicio . '<br>');
	##$object->setTrace('TARIFA BRUTA --> : ' 			 . $tarifa . '<br>');
	$object->setTrace(' ');	
	return $tarifa_descuento, $tarifa_servicio, $tarifa;
}
sub CalculoPilotajeUru
{
	my $object 	= shift;
	my $reglaaux = shift;
	my $regla	= $reglaaux->getProperty('id_regla');
	my $tramos	= "";
	my $escalas;
	my $cantescalas=1;
	my $cant = 1;

	
	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}

    my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt =  " SELECT sailing_draft ";
	$query_stmt .= " FROM isa_operaciones_puertos ";
	$query_stmt .= " WHERE id_operacion = '" . $object->getProperty('id_operacion') . "' ";
	my $query_rec    = $query->queryrecord($query_stmt);
	my $sailing_draft = $query_rec->{'sailing_draft'};

	my $tonel = $buque->getProperty('tonel_bruto');
	my $calado = $buque->getProperty('calado');
	my $bps =  $object->getParametroPrecio('POR_BPS_URUGUAY');

	my $tarifa = 0.00;
	my $tarifa_b_total = 0.00;
	my $tarifa_b_sub = 0.00;
	my $tarifa_b_extra = 0.00;

	if ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NUEVA_PALMIRA'})
	{
		#### ENTRADA - MONTEVIDEO A NUEVA PALMIRA ####
		$object->setTrace('####ENTRADA####');
		#### Lancha de embarco en Montevideo
		my $tarifa_lancha_montevideo = $object->getParametroPrecio('LAUNCH_AT_MONTEVIDEO_URUGUAYAN_PILOT') * 2;
		$object->setTrace('LANCHA DE EMBARCO DE MONTEVIDEO: ' . $tarifa_lancha_montevideo  );

		#### Servicio de practicaje con columnas

			my $tarifa_a = 0.00;
			my $tarifa_b = 0.00;
			my $tarifa_f = 0.00;
			my $tarifa_h = 0.00;
			my $tarifa_j = 0.00;

			$query_stmt  =  " SELECT tons_desde, tons_hasta, a, b, f, h, j ";
			$query_stmt .= " FROM isa_uru_pilotage_tarifas ";
			$query_stmt .= " WHERE 1 = 1 ";
			$query_stmt .= "   AND tons_desde <=   " .  $tonel ;
			$query_stmt .= "   AND  tons_hasta 	>= " .  $tonel ;
			$Std::Config::debugging_digikol->ShowOnDebug('Consulta tonel bruto  --> ' . $query_stmt . '<br>');
			my $query_rec    	= $query->queryrecord($query_stmt);
			$tarifa_a = $query_rec->{'a'};		
			$tarifa_b = $query_rec->{'b'};
			$tarifa_f = $query_rec->{'f'};
			$tarifa_h = $query_rec->{'h'};
			$tarifa_j = $query_rec->{'j'};

			
			$tarifa_b_total = $tarifa_b * 2;

			$object->setTrace('TARIFA B: ' . $tarifa_b . '* 2 =' . $tarifa_b_total);
	

			$Std::Config::debugging_digikol->ShowOnDebug('tarifa total b' . $tarifa_b_total . '<br>');

			#### Toma el 90% de la tarifa de la columna B y se le aplica el param de BPS

			my $tarifa_bpsB = $tarifa_b_total * 0.90 * $bps ;

			$object->setTrace('90% DE LA TARIFA B, APLICANDO EL VALOR DEL BPS: ' . $tarifa_bpsB .' - - '. 'VALOR BPS: ' . ' ' . $bps );

			#### Viatico 

			my $tarifa_viatico = $object->getParametroPrecio('VIATICO_URU') * 2;

			$object->setTrace('VIATICO: ' . $tarifa_viatico );

			#### Toma el 50% de la tarifa de viatico y se le aplica el param de BPS

			my $tarifa_viatico_bps = $tarifa_viatico * 0.50 * $bps ;

			$object->setTrace('50% DE LA TARIFA VIATICO, APLICANDO EL VALOR DEL BPS: ' . $tarifa_viatico_bps );

			$object->setTrace('TARIFA SERVICIO DE FONDEO -  J : ' . $tarifa_j );

			#### Toma el 90% de la tarifa de la columna J y se le aplica el param de BPS

			my $tarifa_bpsJ = $tarifa_j * 0.90 * $bps;

			$object->setTrace('90% DE LA TARIFA J, APLICANDO EL VALOR DEL BPS: ' . $tarifa_bpsJ .' - - '. 'VALOR BPS: ' . ' ' . $bps );

			#### Nominacion

			my $tarifa_nominacion = $object->getParametroPrecio('PILOT_NOMINATION_URUGUAY');

			$object->setTrace('NOMINACION DE PRACTICO: ' . $tarifa_nominacion );

			#### Traslado de Montevideo a NVP - terrestre

			my $tarifa_translado = $object->getParametroPrecio('LAND_TRANSPORT_TO_NUEVA_PALMIRA');

			$object->setTrace('TRANSLADO MONTEVIDEO A NUEVA PALMIRA: ' . $tarifa_translado );

			#### Lancha de desembarco terminal Navios

			my $tarifa_lancha = $object->getParametroPrecio('LAUNCH_AT_NUEVA_PALMIRA_NAVIOS_PILOT');
			$object->setTrace('LANCHA DE DESEMBARCO TERMINAL NAVIOS: ' . $tarifa_lancha );

			#### Tarifa de entrada

			my $tarifa_in = $tarifa_lancha_montevideo + $tarifa_b_total + $tarifa_bpsB + $tarifa_viatico + $tarifa_viatico_bps +
							$tarifa_j + $tarifa_bpsJ + $tarifa_nominacion + $tarifa_translado + $tarifa_lancha;

			$object->setTrace('TARIFA TOTAL DE ENTRADA: ' . $tarifa_in );

			#### SALIDA NVP A MONTEVIDEO ####
			$object->setTrace('####SALIDA####');
			#### Nominacion

			$object->setTrace('NOMINACION DE PRACTICO: ' . $tarifa_nominacion );

			#### Traslado de Montevideo a NVP - terrestre


			$object->setTrace('TRANSLADO MONTEVIDEO A NUEVA PALMIRA: ' . $tarifa_translado );

			### Tarifa B
			if ($sailing_draft < 29.0026){
				
				$tarifa_b_total = $tarifa_b * 2;

				$object->setTrace('TARIFA B: ' . $tarifa_b . '* 2 =' . $tarifa_b_total);
				
			}else{
				$tarifa_b_sub = $tarifa_b * 2;
				$tarifa_b_extra = $tarifa_b_sub * 0.05;
				$tarifa_b_total = $tarifa_b_sub + $tarifa_b_extra;
			
				$object->setTrace('TARIFA B: (' . $tarifa_b . '* 2) + 5% (ADICIONAL 5% POR CALADO MAYOR A 29.0026) =' . $tarifa_b_total);
			}

			#### Toma el 90% de la tarifa de la columna B y se le aplica el param de BPS
			my $tarifa_bpsB = $tarifa_b_total * 0.90 * $bps ;
			$object->setTrace('90% DE LA TARIFA B, APLICANDO EL VALOR DEL BPS: ' . $tarifa_bpsB .' - - '. 'VALOR BPS: ' . ' ' . $bps );

			#### Viatico 

			$object->setTrace('VIATICO: ' . $tarifa_viatico );

			#### Toma el 50% de la tarifa de viatico y se le aplica el param de BPS

			$object->setTrace('50% DE LA TARIFA VIATICO, APLICANDO EL VALOR DEL BPS: ' . $tarifa_viatico_bps );


			#### Lancha de embarco en Montevideo
			
			$object->setTrace('LANCHA DE EMBARCO DE MONTEVIDEO: ' . $tarifa_lancha_montevideo  );

			my $tarifa_out = $tarifa_nominacion + $tarifa_translado + $tarifa_b_total + $tarifa_bpsB + $tarifa_viatico + $tarifa_viatico_bps
								 + $tarifa_lancha_montevideo;

			$object->setTrace('TARIFA TOTAL DE SALIDA : ' . $tarifa_out);					

			$tarifa = $tarifa_in + $tarifa_out;

			$object->setTrace('TARIFA TOTAL : ' . $tarifa);					 

	} 

	#### Analizo acuerdo comercial #####
	
	my $tarifa_bruta = $tarifa;
	my $tarifa_total = $tarifa_bruta;
	
	if ( $regla ne 0 )
		{
			if ($reglaaux->getProperty('valor1') )
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa_total 			= $reglaaux->getProperty('valor1');
		
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa_total 			= $tarifa_total - ($tarifa_total * $reglaaux->getProperty('valor1')/100);
				}
			} else {
				$regla = 0;
			}	
				
		}
		
	
	$Std::Config::debugging_digikol->ShowOnDebug('ID REGLA --> : ' . $regla . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa_total . '<br>');
		
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> TRACE RIVER URUGUAY PILOTAGE  <br> ' . $object->getProperty('traces') . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');


	if ($tarifa_total == 0)
	{
		$object->setProperty('precio_total',		0);
		$object->setProperty('descuento_ac',		0);
		$object->setProperty('precio_bruto_total',	0);
		$object->setProperty('cant',				0);
		$object->setProperty('precio_unitario',		0);
		$object->setProperty('id_regla',		0);
	}
	else
	{
		$object->setProperty('precio_total',		$tarifa_total);
		$object->setProperty('descuento_ac',		$tarifa_bruta - $tarifa_total );
		$object->setProperty('precio_bruto_total',	$tarifa_bruta);
		$object->setProperty('cant',			$cant);
		$object->setProperty('precio_unitario',	$tarifa);
		$object->setProperty('id_regla',		$regla);
	}
		
}


							
sub TollDuesxCanalGarcia {
		
	my $object	= shift;	
	my $trn		= shift;
	my $calado	= shift;
	my $viaje	= shift;
	
	
	### Balizamiento
	$object->setTrace('trn --> : ' . $trn . ' $calado --> : ' . $calado );
	
	my $balizamiento = $trn * ((  $object->getParametroPrecio('PORC_BUOYAGE_RIOVIA') * 
									$object->getParametroPrecio('PRECIO_BASICO_RIOVIA'))/100) * $viaje;
	
	$object->setTrace('balizamiento --> : ' . $balizamiento );
	
	### Factor de Corrección
	my $var_fc = 0.00;
	if ( $calado <= $object->getParametroPrecio('CALADO_REFERENCIA_RIOVIA'))
		{ $var_fc = $object->getParametroPrecio('CALADO_REFERENCIA_RIOVIA');} 
	elsif ($calado <= $object->getParametroPrecio('PROF_NOMINAL_RIOVIA'))
		{ $var_fc = $calado;}	
	else 
		{ $var_fc = $object->getParametroPrecio('PROF_NOMINAL_RIOVIA');}

	my $factor_corr = ($var_fc - $object->getParametroPrecio('CALADO_REFERENCIA_RIOVIA')	)/$calado;
	
	$object->setTrace('Factor de corrección --> : ' . $factor_corr);
	
	### Dragado
	my $dragado = $trn * (($object->getParametroPrecio('PORC_DREDGING_RIOVIA') * 
								$object->getParametroPrecio('PRECIO_BASICO_RIOVIA'))/100) * $factor_corr *$viaje;
	
	$object->setTrace('Dragado --> : ' . $dragado);
	
	my $recorrido = $balizamiento + $dragado;
	
	$object->setTrace('Recorrido x Garcia  --> : ' . $recorrido);
	
	return $recorrido;
	
	

}

sub  PilotajeParanaxCanal {

	my $object					= shift;
	my $puerto_desde			= shift;
	my $puerto_hasta			= shift;
	my $fiscal_unit				= shift;
	my $fiscal_unit_parana_dist	= shift;
	my $coeficiente_fiscal 		= shift;
	my $codigo_sgsep 			= shift;
	my $launch_services 		= shift;
	my $draft					= shift;
	my $distancia				= shift;
	my $ultimo_puerto			= shift;						 


	
						
	##$object->setTrace('CF * UF(8)  : '	 	. $fiscal_unit . ' * ' . $coeficiente_fiscal );
	##$object->setTrace('Km * 12 UF) : ' 		. $distancia   . ' * ' . $fiscal_unit_parana_dist);
	##$object->setTrace('VALOR DEL SGSEP : ' 	. $codigo_sgsep );
	##$object->setTrace('Launch Services:  '	. $launch_services );
					
	my $tarifa_base 		= $fiscal_unit * $coeficiente_fiscal;
	my $tarifa_distancia  	= $distancia * $fiscal_unit_parana_dist;

	my $tarifa_comp			=  $tarifa_base  + $tarifa_distancia;
				
	##$object->setTrace('CF * UF(8)  : ' . $tarifa_base );
	##$object->setTrace('Km * 12 UF) : ' . $tarifa_distancia);
					
	my $draft_surcharge = 0;
	my $trace_draft; 				
	if ( ( $draft >28) && ($draft <=30) ){
		$draft_surcharge = $tarifa_comp * 0.075;
		$trace_draft = 0.075;
	}elsif (($draft >30.00) && ($draft <= 32)){
		$draft_surcharge = $tarifa_comp * 0.15;
		$trace_draft = 0.15;
	} elsif (($draft > 32) && ($draft <= 34)){
		$draft_surcharge = $tarifa_comp * 0.225;
		$trace_draft = 0.225;
	} elsif (($draft >34) ) {
		$draft_surcharge = $tarifa_comp * 0.3;
		$trace_draft = 0.3;
	}
	if (!$ultimo_puerto){
		$object->setTrace('Ship\'s Draft : ' . $trace_draft );	
	}	
						
	##$object->setTrace('draft: ' . $draft  . '--- ** DRAFT_SURCHARGE : ' . $draft_surcharge);
	
					
	# Calculo la cantidad de pilotos
	my $cant_pilotos = 1;
	if ($distancia > 120)
		{$cant_pilotos = 2;}
		
	if (!$ultimo_puerto){
		#	$object->setTrace('Cantidad de pilotos -->  ' . $cant_pilotos);
		$object->setTrace('( usd '.$fiscal_unit.' * Vessel\'s Fiscal Coefficient * '.$cant_pilotos.' pilots):  '.$tarifa_base * $cant_pilotos.' ');
		$object->setTrace('( usd '.$fiscal_unit_parana_dist.' * Nbr km travelled * '.$cant_pilotos.' pilots): '.$tarifa_distancia * $cant_pilotos.' ');
	
		$object->setTrace('% Exceeding draft: '.$draft_surcharge * $cant_pilotos);	
	}	
	my $launch_sgsep = $codigo_sgsep + $launch_services;
	if (!$ultimo_puerto){
		$object->setTrace('Connected services ( Transportation + Pilots boats ): ' . $launch_sgsep * $cant_pilotos);	
	}							
	my $recorrido  = $tarifa_base + $tarifa_distancia + $codigo_sgsep + $launch_services ;
	my $subtotal = ($recorrido * $cant_pilotos) + ($draft_surcharge * $cant_pilotos);
	
	if (!$ultimo_puerto){
		$object->setTrace('Subtotal: ' . $subtotal );														  
	}
	return ($recorrido * $cant_pilotos, $draft_surcharge * $cant_pilotos) ;

}


sub CalculoLightDues{
	my $object 	= shift;
	my $reglaaux= shift;

	my $tarifa			= 0;
	my $regla			= $reglaaux->getProperty('id_regla');
	my $calado_entrada 	= "";
	my $calado_salida  	= "";

	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
	
	if (!$object->getProperty('id_puerto'))
		{
			$object->setError('No se seteó el Puerto.');
			return;
		}
	if ( !$object->getProperty('id_operacion'))
	{	
		if (!$object->getProperty('arrival_draft'))
		{
			$object->setError('No se seteó calado de entrada.');
			return;
		}
		else
		{
			$calado_entrada = $object->getProperty('arrival_draft');
		}	
			
		if (!$object->getProperty('sailing_draft'))
		{
			$object->setError('No se seteó calado de salida.');
			return;
		}
		else
		{
			$calado_salida = $object->getProperty('sailing_draft');
		}		
	}
	my $vnrt = $buque->getProperty('tonel');
	
	if (!$object->getProperty('dias'))
	{
		if (!$object->getProperty('obj_fecha_desde'))
		{
			$object->setError('No se seteó el parámetro de días o en su defecto la fecha desde');
			return;
		}
		if (!$object->getProperty('obj_fecha_hasta'))
		{
			$object->setError('No se seteó el parámetro de días o en su defecto la fecha hasta');
			return;
		}
		my $fecha_desde=$object->getProperty('obj_fecha_desde');
		my $fecha_hasta=$object->getProperty('obj_fecha_hasta');

		$object->setProperty('dias', $fecha_hasta->restofecha($fecha_desde));
	}


	# Calculo según el puerto
	if (($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'ROSARIO'})	 			||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'ALVEAR'})				||
		##($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'VILLA_CONSTITUCION'})	||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'GENERAL_LAGOS'})			||
	    ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO'})			||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_TIMBUES'}) 	||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_2ND_CHANNEL'})||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_NIDERA_NORTE'}) 	
	   )
		{
			# Calculo Tarifa para Rosario
			##$tarifa = $vnrt * 0.073 * 1.4;
			$object->setTrace("Tarifa Ligth Dues:" .  $vnrt . " * 0.059 * 1.2 "  );
			$tarifa = $vnrt * 0.059 * 1.2;
		}
		elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_NICOLAS'})
		{
			if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_SIDERAR'})
			{ 	
					$object->setTrace("Tarifa Ligth Dues:" .  $vnrt . " * 0.058 * 1.2 "  );
					$tarifa = $vnrt * 0.058 * 1.2;
			}
			else
			{
				if ( $object->getProperty('id_operacion'))
				{
					my  $txtconsulta  = " SELECT  iop.id_puerto, iop.tn_carga, iop.tipo_carga, iop.arrival_draft, iop.sailing_draft ";
						$txtconsulta .= "   FROM isa_operaciones_puertos iop ";
						$txtconsulta .= "  WHERE iop.id_operacion 	= " . $object->getProperty('id_operacion');
						$txtconsulta .= "    AND iop.id_puerto		= '" . $object->getProperty('id_puerto') . "' ";
						$txtconsulta .= "    AND iop.parada 		= " . $object->getProperty('parada');
					
	
						$object->setTrace("busco calados de entrada y salida  : " . $txtconsulta . ' <br>');
						my $query		= Std::Query->new($object->{'CONEXION'});
						my $cal_rec      = $query->queryrecord($txtconsulta);
	
					if ( $cal_rec->{'arrival_draft'} )
					{
						$calado_entrada =  $cal_rec->{'arrival_draft'};
					}
				
					if ( $cal_rec->{'sailing_draft'} )
					{
						$calado_salida =  $cal_rec->{'sailing_draft'};
					}
				}	
				
				my $fc = 0.00;
				my $ft = 0.00;
				my $calado_mayor = $calado_entrada;
			
				if ( $calado_entrada < $calado_salida ) 
				{
					$calado_mayor = $calado_salida;
				}	
			
				$object->setTrace("Calado Mayor  : " . $calado_mayor );
				if ( $calado_mayor <= 15)
				{
					$fc = $object->getParametroPrecio('DRAFT_TRANCHE_LESS15');
				} elsif ( $calado_mayor <= 25)	
				{
					$fc = $object->getParametroPrecio('DRAFT_TRANCHE_UPTO25');
				} elsif ($calado_mayor <= 35)	
				{
					$fc = $object->getParametroPrecio('DRAFT_TRANCHE_UPTO35');
				} else {
					$fc = $object->getParametroPrecio('DRAF_TRANCE_OVER35');
				}
			
				if ( $buque->getProperty('tonel') <= 100)
				{
					$ft= $object->getParametroPrecio('NRT_LESSTHAN100');
				} elsif ( $buque->getProperty('tonel') <= 3000)	
				{
					$ft = $object->getParametroPrecio('NRT_UPTO3000');
				} elsif ( $buque->getProperty('tonel') <= 10000)	
				{
					$ft = $object->getParametroPrecio('NRT_UPTO10000');
				} elsif ( $buque->getProperty('tonel') <= 20000)	
				{
					$ft = $object->getParametroPrecio('NRT_UPTO20000');
				}else {
					$ft = $object->getParametroPrecio('NRT_OVER20000');
				}
			
				$object->setTrace("Tarifa San Nicolas Ligth Dues: tonel * 0.50 * fc * ft .....> "  );
				$object->setTrace('Tarifa San Nicolas Ligth Dues: tonel -->  ' . $vnrt );
				$object->setTrace('Tarifa San Nicolas Ligth Dues: fc/ft -->  ' . $fc . "/" . $ft);
				$tarifa =  $vnrt * 0.25 * $fc * $ft;
				$object->setTrace('Tarifa San Nicolas FULL -->  ' . $tarifa);
				$object->setTrace('Terminal -->  ' . $object->getProperty('id_terminal'));
			}
		}	
	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NUEVA_PALMIRA'})
		{
			###Calculo para nueva palmira de light dues, es el mismo para todas las terminales: TRN * USD 0,10
			if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_NAVIOS_GRANOS'} || $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_NAVIOS_MINERAL'} || $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_TGU'} || $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ANP'} || $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ONTUR'})
				{ 	
					$tarifa = $vnrt * 0.10;
				}
			else{
			if ( $object->getProperty('id_operacion'))
			{
				my  $txtconsulta  = " SELECT  iop.id_puerto, iop.tn_carga, iop.tipo_carga, iop.arrival_draft, iop.sailing_draft ";
					$txtconsulta .= "   FROM isa_operaciones_puertos iop ";
					$txtconsulta .= "  WHERE iop.id_operacion 	= " . $object->getProperty('id_operacion');
					$txtconsulta .= "    AND iop.id_puerto		= '" . $object->getProperty('id_puerto') . "' ";
					$txtconsulta .= "    AND iop.parada 		= " . $object->getProperty('parada');
					
	
				$object->setTrace("busco calados de entrada y salida  : " . $txtconsulta . ' <br>');
				my $query		= Std::Query->new($object->{'CONEXION'});
				my $cal_rec      = $query->queryrecord($txtconsulta);
	
				if ( $cal_rec->{'arrival_draft'} )
				{
					$calado_entrada =  $cal_rec->{'arrival_draft'};
				}
				
				if ( $cal_rec->{'sailing_draft'} )
				{
					$calado_salida =  $cal_rec->{'sailing_draft'};
				}
			}	
				
			my $fc = 0.00;
			my $ft = 0.00;
			my $calado_mayor = $calado_entrada;
			
			if ( $calado_entrada < $calado_salida ) 
			{
				$calado_mayor = $calado_salida;
			}	
			
			$object->setTrace("Calado Mayor  : " . $calado_mayor );
			if ( $calado_mayor <= 15)
			{
				$fc = $object->getParametroPrecio('DRAFT_TRANCHE_LESS15');
			} elsif ( $calado_mayor <= 25)	
			{
				$fc = $object->getParametroPrecio('DRAFT_TRANCHE_UPTO25');
			} elsif ($calado_mayor <= 35)	
			{
				$fc = $object->getParametroPrecio('DRAFT_TRANCHE_UPTO35');
			} else {
				$fc = $object->getParametroPrecio('DRAF_TRANCE_OVER35');
			}
			
			if ( $buque->getProperty('tonel') <= 100)
			{
				$ft= $object->getParametroPrecio('NRT_LESSTHAN100');
			} elsif ( $buque->getProperty('tonel') <= 3000)	
			{
				$ft = $object->getParametroPrecio('NRT_UPTO3000');
			} elsif ( $buque->getProperty('tonel') <= 10000)	
			{
				$ft = $object->getParametroPrecio('NRT_UPTO10000');
			} elsif ( $buque->getProperty('tonel') <= 20000)	
			{
				$ft = $object->getParametroPrecio('NRT_UPTO20000');
			}else {
				$ft = $object->getParametroPrecio('NRT_OVER20000');
			}
			
			$object->setTrace("Tarifa San Nicolas Ligth Dues: tonel * 0.50 * fc * ft .....> "  );
			$object->setTrace('Tarifa San Nicolas Ligth Dues: tonel -->  ' . $vnrt );
			$object->setTrace('Tarifa San Nicolas Ligth Dues: fc/ft -->  ' . $fc . "/" . $ft);
			$tarifa =  $vnrt * 0.25 * $fc * $ft;
			$object->setTrace('Tarifa San Nicolas FULL -->  ' . $tarifa);
			$object->setTrace('Terminal -->  ' . $object->getProperty('id_terminal'));
			
		
		}
	}	
	elsif ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'RAMALLO'})	
		{
			$tarifa = $vnrt * 0.058;
		}
	elsif ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NECOCHEA'} || $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'VILLA_CONSTITUCION'})
	{
			$tarifa = $vnrt * 0.073;
	}	
	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'BAHIA_BLANCA'})
		{
				## Al parecer no se calcula Light dues  en Bahia Blanca.
			$tarifa = $vnrt * 0.37 * $object->getProperty('dias');
		}	
	else
		{
			$object->setError('No hay algoritmo de cálculo para Light Dues para el puerto.');
			return;
		}

	
	
	$object->setTrace('Tarifa Ligth Dues :  ' . $tarifa );
	my $parada_anterior = $object->getProperty('parada') - 1;
	my $obj_puerto 	= Ope::Puerto->new($object->getProperty('CONEXION'),$object->getProperty('id_puerto'));
	$object->setTrace(' Ligth Dues - Parada -->:  ' . $parada_anterior );
	
	
	
	my  $txtconsulta  = " SELECT ioi.*, iop.id_puerto, iop.tn_carga, iop.tipo_carga, ip.costa, ip.id_grupo, ip.descrip_general ";
	$txtconsulta .= "   FROM isa_operaciones_items ioi, isa_operaciones_puertos iop, isa_puertos ip ";
	$txtconsulta .= "  WHERE ioi.id_operacion 	= " . $object->getProperty('id_operacion');
	$txtconsulta .= "    AND ioi.id_item 		= " . $Ope::Config::items_especiales->{'LIGHTDUES'};
	$txtconsulta .= "    AND ioi.id_operacion	=  iop.id_operacion " ;
	$txtconsulta .= "    AND ioi.parada 		=  iop.parada " ;
	$txtconsulta .= "    AND iop.id_puerto  	=  ip.id_puerto " ;
	##$txtconsulta .= "    AND ip.id_grupo		= 1 " ;
	##$txtconsulta .= "    AND ip.descrip_general	= 'SAN LORENZO' " ;
	# if ( $parada_anterior > 0 )
	# {
		# $txtconsulta .= "    AND ioi.parada	= " . $parada_anterior ;
	# }	
	$object->setTrace(' Ligth Dues - Parada -->:  Busco el item previamente cargado al grupo 1. : ' . $txtconsulta . ' <br>');
	my $query		= Std::Query->new($object->{'CONEXION'});
	my $lin_rec       = $query->queryrecord($txtconsulta);
	
	if ( ($lin_rec->{'descrip_general'} eq $obj_puerto->getProperty('descrip_general')) || 
			($lin_rec->{'id_puerto'} eq  $obj_puerto->getProperty('id_puerto'))
		)
		{	$tarifa = 0;}
		
		
	my $tarifa_bruta = $tarifa;
	
	if ( $regla ne 0 )
	{
			if ($reglaaux->getProperty('valor1') )
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa			= $reglaaux->getProperty('valor1');
		
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa			= $tarifa - ($tarifa * $reglaaux->getProperty('valor1')/100);
				}
			} else {
				$regla = 0;
			}	
				
	}
		

	$object->setProperty('precio_total',	$tarifa);
	$object->setProperty('descuento_ac',	$tarifa_bruta - $tarifa);
	$object->setProperty('precio_bruto_total',	$tarifa_bruta);
	$object->setProperty('cant',			1);
	$object->setProperty('precio_unitario',	$tarifa);
	$object->setProperty('id_regla',	$regla);
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');	
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> '	.  $object->getProperty('traces')  . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');	
}

sub CalculoShoreGangway{
	my $object 	= shift;
	my $reglaaux = shift;
	
	my $regla = $reglaaux->getProperty('id_regla');

	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
	
	if (!$object->getProperty('dias'))
		{
			if (!$object->getProperty('obj_fecha_desde'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha desde');
					return;
				}
			if (!$object->getProperty('obj_fecha_hasta'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha hasta');
					return;
				}

			my $fecha_desde=$object->getProperty('obj_fecha_desde');
			my $fecha_hasta=$object->getProperty('obj_fecha_hasta');

			$object->setProperty('dias', $fecha_hasta->restofecha($fecha_desde) + 1);
		}

	
	my $tarifa	= 0;
	
	
	if ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'BAHIA_BLANCA'})
	{
			
			$object->setTrace('265*2 + 205 * DIAS. Dias:' .  $object->getProperty('dias') );
			### $tarifa = 265 * 2 + 150 * $object->getProperty('dias');20/12/2023
			$tarifa = 265 * 2 + 205 * $object->getProperty('dias');
			
	}elsif ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NECOCHEA'})
	{
			## los $400 * 2 son el valor de la colocaciòn y sacado de la planchada. Los 150 es el valor del alquiler por el dìa. 
			$object->setTrace('400*2 + 250 * DIAS. Dias:' .  $object->getProperty('dias') );
			##$tarifa = 300 * 2 + 150 * $object->getProperty('dias'); 20/12/2023
			$tarifa = 400 * 2 + 250 * $object->getProperty('dias');
			
	}	
	else
		{
			$object->setError('No hay algoritmo de cálculo para Shore Gangway para este puerto.');
			return;
		}
		
	$object->setTrace('Tarifa Shore gangway: ' . $tarifa );
	my $tarifa_bruta = $tarifa;
	
	if ( $regla ne 0 )
		{
			if ($reglaaux->getProperty('valor1') )
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa 			= $reglaaux->getProperty('valor1');
		
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa 			= $tarifa - ($tarifa * $reglaaux->getProperty('valor1')/100);
				}
			} else {
				$regla = 0;
			}	
				
		}
		
		
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');	
	$Std::Config::debugging_digikol->ShowOnDebug('<br> ' . $object->getProperty('traces') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');
	$object->setProperty('precio_total',	$tarifa);
	$object->setProperty('precio_bruto_total',	$tarifa_bruta);
	$object->setProperty('descuento_ac',	$tarifa_bruta - $tarifa);
	$object->setProperty('cant',			1);
	$object->setProperty('precio_unitario',	$tarifa);
	$object->setProperty('id_regla',	 $regla);
	
}
sub CalculoPortDues{
	my $object 		= shift;
	my $reglaaux	= shift;

	my $regla		= $reglaaux->getProperty('id_regla');
	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	my $no_cobra	= 0;
	my $trace;
		if ($object->getProperty('id_puerto')){
		my $puertoaux =	Ope::Puerto->new($object->getProperty('CONEXION'),$object->getProperty('id_puerto'));
		$object->setTrace('Puerto:  ' . $puertoaux->getProperty('descripcion'). ' ' );
	}								
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}

	if (!$object->getProperty('dias'))
		{
			if (!$object->getProperty('obj_fecha_desde'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha desde');
					return;
				}
			if (!$object->getProperty('obj_fecha_hasta'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha hasta');
					return;
				}

			my $fecha_desde=$object->getProperty('obj_fecha_desde');
			my $fecha_hasta=$object->getProperty('obj_fecha_hasta');

			$object->setProperty('dias', $fecha_hasta->restofecha($fecha_desde) + 1);
		}

	my $vnrt = $buque->getProperty('tonel');

	if (!$object->getProperty('id_puerto'))
		{
			$object->setError('No se seteó el puerto');
			return;
		}

	my $loa			= $buque->getProperty('eslora');
	my $vnrt 		= $buque->getProperty('tonel');
	my $gross		= $buque->getProperty('tonel_bruto');											 
	my $obj_puerto 	= Ope::Puerto->new($object->getProperty('CONEXION'),$object->getProperty('id_puerto'));
	my $tarifa		= 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug(' Calculos.pm -> Calculo PortDues -- TONEL ***  >' 	. $buque->getProperty('tonel') .  '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Calculos.pm -> Calculo PortDues -- ID_PUERTO *** >' 	. $object->getProperty('id_puerto') .  '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Calculos.pm -> Calculo PortDues -- Cant Dias *** >' 	. $object->getProperty('dias') .  '<br>');

	# Calculo según el puerto
	if (($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'ROSARIO'})	 			||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'RAMALLO'})				||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'ALVEAR'})				||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'VILLA_CONSTITUCION'})	||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'GENERAL_LAGOS'})			||
	    ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO'}) 			||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_TIMBUES'}) 	||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_2ND_CHANNEL'})||
		($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_NIDERA_NORTE'})
	   )
		{
			
			
			
			#$tarifa = $vnrt * 0.138 * 1.4 * $object->getProperty('dias');
			#$object->setTrace('Tarifa: ' . $vnrt . "*0.30*" . $object->getProperty('dias') );
			#$tarifa = $vnrt * 0.138 * 1.4 * $object->getProperty('dias');
			#$object->setTrace('Terminal: ' 	. $object->getProperty('id_terminal') );
			#$object->setTrace('OIL COMB: ' 	. $Ope::Config::terminales->{'ARSLO_OIL_COMBUSTIBLES'} );
			#$object->setTrace('AXION: ' 	. $Ope::Config::terminales->{'ARSLO_AXION_ENERXY'} );
			#$object->setTrace('PAmpa: ' 	. $Ope::Config::terminales->{'ARSLO_PAMPA_ENERGIA'} );
		
			
			if ( 
				($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSLO_AXION_ENERXY'})		||
				($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSLO_OIL_COMBUSTIBLES'})	||
				($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSLO_PAMPA_ENERGIA'})		||
				($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_SIDERAR'})			||
				($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ALONO_CENTRAL_TIMBUES'})	||
				($object->getProperty('id_terminal') == $Ope::Config::terminales->{'SLORE_CHACABUCO_YPF'})		||
				($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARGRL_SHELL_TERMINAL'})				
			)
				{ 	
					$tarifa = 0; 
					$no_cobra = 1;
				}
			else 	
				{ $tarifa = $vnrt * 0.37 * $object->getProperty('dias'); 
				  $object->setTrace('Calculation: NRT ' . $vnrt . " * 0.37 * " . $object->getProperty('dias'). " DAYS" );

				}
			##$object->setTrace('Tarifa luego del calculo : ' . $tarifa);
			
		}
	elsif (	($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_NICOLAS'}))
	 
	{
			if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_SIDERAR'} ||
				$object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_CENTRAL_TERMICA'}) {
				$tarifa = 0; 
				$no_cobra = 1;
				}else{
			
			$object->setTrace('Calculation: NRT ' . $vnrt . " * 0.35 * " . $object->getProperty('dias'). " DAYS" );
			$tarifa = $vnrt * 0.35 * $object->getProperty('dias');
			}
	}		
	elsif (	$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'BAHIA_BLANCA'}	)
	{
			##$tarifa = $vnrt * 0.138 * 1.4 * $object->getProperty('dias');
			$object->setTrace('Calculation: NRT ' . $vnrt . " * 0.37 * " . $object->getProperty('dias'). " DAYS" );
			$tarifa = $vnrt * 0.37 * $object->getProperty('dias');
			##$Std::Config::debugging_digikol->ShowOnDebug(' Calculos.pm -> Calculo PortDues -- Tarifa *** >' 	. $tarifa .  '<br>');

	}
	elsif (	$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NECOCHEA'})
	{
			##$tarifa = $vnrt * 0.138 * 1.4 * $object->getProperty('dias');
			$object->setTrace('Calculation: NRT ' . $vnrt . " * 0.37 * " . $object->getProperty('dias'). " DAYS" );
			$tarifa = $vnrt * 0.37 * $object->getProperty('dias');
			##$Std::Config::debugging_digikol->ShowOnDebug(' Calculos.pm -> Calculo PortDues -- Tarifa *** >' 	. $tarifa .  '<br>');

	}		
	elsif ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'CAMPANA'})
		{
			my $tarifa_en_dias = $vnrt * 0.151 * $object->getProperty('dias');

			# Verifico Mínimo
			my $dias_bloque;

			if ($loa < 120)
				{$dias_bloque = 3;}
			elsif (($loa >= 120) && ($loa < 135))
				{$dias_bloque = 2;}
			else
				{$dias_bloque = 3;}

			my $bloques = ceil($object->getProperty('dias') / $dias_bloque);
			my $tarifa_en_bloques = $bloques * 1000;

			if ($tarifa_en_dias > $tarifa_en_bloques)
				{$tarifa = $tarifa_en_dias;
				$object->setTrace('Calculation: NRT ' . $vnrt . " * 0.151 * " . $object->getProperty('dias')." DAYS");
				}
			else
				{$tarifa = $tarifa_en_bloques;
				$object->setTrace('Calculation: NRT ' . $vnrt . " * 0.151 * " . $object->getProperty('dias')." DAYS / ".$dias_bloque." BLOCKS");
				}
		}
	##Agrego puerto nueval palmira. Calculo port dues según terminal
	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NUEVA_PALMIRA'} )
	{
		if ( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_NAVIOS_GRANOS'}  )
			{
				##Calculo terminal navios granos: TRN *USD 0,0275* HORAS 			

				$tarifa = $vnrt * 0.0275 * $object->getProperty('dias') * 24;
				
				$object->setTrace('Calculation: NRT ' . $vnrt . " * 0.0275 * " . $object->getProperty('dias')." DAYS * 24 HOURS");
			}
			elsif( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_NAVIOS_MINERAL'} )
			{
				##Calculo terminal navios mineral: TRN *USD 0,055* HORAS 

				$tarifa = $vnrt * 0.055 * $object->getProperty('dias') * 24;
				$object->setTrace('Calculation: NRT ' . $vnrt . " * 0.055 * " . $object->getProperty('dias')." DAYS * 24 HOURS");
				
			}
			elsif( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_TGU'} || $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ANP'} )
			{
				##Calculo terminal tgu y anp: (GROSS*0,14)+(0,73*LOA*HORA)

				$tarifa = ( $gross * 0.14 ) + (0.73 * $loa * ($object->getProperty('dias') * 24) );
				$object->setTrace('Calculation: (GROSS '.$gross.' * 0.14) + (0.73 * LOA '.$loa.' * '.($object->getProperty("dias")*24).' HOURS)');
				
			}elsif( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ONTUR'})
			{
				##Calculo terminal ontur: (GROSS*0,4)+(0,7*LOA*HORA)

				$tarifa = ( $gross * 0.4 ) + (0.7 * $loa * ($object->getProperty('dias') * 24) );
				
				$object->setTrace('Calculation: (GROSS '.$gross.' * 0.4) + (0.7 * LOA '.$loa.' * '.($object->getProperty("dias")*24).' HOURS)');

			}
	}
	else
		{
			$object->setError('No hay algoritmo de cálculo para Port Dues.');
			return;
		}
		
	$object->setTrace('Total: ' . $tarifa );
	
	my $tarifa_bruta = $tarifa;
	
	if ( $regla ne 0 && !$no_cobra)
	{
			if ($reglaaux->getProperty('valor1') )
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa 			= $reglaaux->getProperty('valor1');
		
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa			= $tarifa - ($tarifa * $reglaaux->getProperty('valor1')/100);
				}
			} else {
				$regla = 0;
			}	
				
	}

	$trace = $object->setTrace('');							
	if (!$object->getProperty('id_operacion'))
	{
		## Verifico si entra por cálculo manual de sección individual
        $Std::Config::debugging_digikol->ShowOnDebug('Entro por cálculos ... <br>');
			
	}else{
	
	## en el caso de que sean del grupo 1 debe modificarse el port dues para que sume la cantidad de días en el primer puerto
	if ( $obj_puerto->getProperty('id_grupo') eq 1 )
	{
	
		if ( !$no_cobra	)
		{	
			# Es del grupo SAN LORENZO - ROSARIO
			## Me fijo que ya no tenga cargado otro Port Dues
			my  $txtconsulta  = " SELECT ioi.id_item, ioi.parada, iop.id_puerto ";
				$txtconsulta .= "   FROM isa_operaciones_items ioi, isa_operaciones_puertos iop, isa_puertos ip ";
				$txtconsulta .= "  WHERE ioi.id_operacion 	= " . $object->getProperty('id_operacion');
				$txtconsulta .= "    AND ioi.id_item 		= " . $object->getProperty('id_item');
				$txtconsulta .= "    AND ioi.id_operacion	=  iop.id_operacion " ;
				$txtconsulta .= "    AND ioi.parada 		=  iop.parada " ;
				$txtconsulta .= "    AND iop.id_puerto  	=  ip.id_puerto " ;
				$txtconsulta .= "    AND ip.id_grupo 		= 1 " ;
				$Std::Config::debugging_digikol->ShowOnDebug('Busco el port dues previamente cargado. : ' . $txtconsulta . ' <br>');
				my $query		= Std::Query->new($object->{'CONEXION'});
				my $lin_rec       = $query->queryrecord($txtconsulta);
											
				$Std::Config::debugging_digikol->ShowOnDebug('Existe Port dues cargado ??  : ' . $lin_rec->{'linea'} . ' <br>');
				if ( $lin_rec->{'id_item'})
				{
					my $operacionaux = Ope::Operacion->new($object->{'CONEXION'}, $object->getProperty('id_operacion'));
					
					if ( $operacionaux->getProperty('id_estado_actual') eq 'BO')
					{
						my $descuento	= $tarifa_bruta - $tarifa;
						my $txtconsulta  = " UPDATE isa_operaciones_items
											SET precio_unitario_cotiz 	= precio_unitario_cotiz +  " .  $tarifa . ", 
												precio_total_cotiz		= precio_total_cotiz 	+  " .  $tarifa . ",
												precio_unitario_real	= precio_unitario_real 	+  " .  $tarifa . ",
												precio_total_real		= precio_total_real 	+  " .  $tarifa . ",
												fecha_fin_prestacion	= DATEADD(day," . 
																		 $object->getProperty('dias') .
																		 ", fecha_inicio_prestacion), 
												descuento_ac			= descuento_ac 			+  " . $descuento . " ,
												precio_bruto_total		= precio_bruto_total 	+  " . $tarifa_bruta . "
										  WHERE id_operacion 		= " . $object->getProperty('id_operacion');
						$txtconsulta .= " 	AND id_item				= " . $lin_rec->{'id_item'};
						$txtconsulta .= " 	AND parada				= " . $lin_rec->{'parada'};
						my $query	= Std::Query->new($object->{'CONEXION'});
						$Std::Config::debugging_digikol->ShowOnDebug('Actualizo el item de portDues : ' . $txtconsulta . ' <br>');
						$query->ejecuta($txtconsulta);	
					
						$Std::Config::debugging_digikol->ShowOnDebug('Actualice!!!!! <br>');
						$operacionaux->UpdateTrace($object->getProperty('id_operacion'),  $lin_rec->{'id_item'}, $lin_rec->{'parada'},  $tarifa_bruta, $trace);
							
						$tarifa = 0;
	   					$tarifa_bruta = 0;
						} else {
							$object->setProperty('trace_'.$object->getProperty('id_item'), $trace);
						}
					}
					$object->setProperty('trace_'.$object->getProperty('id_item'), $trace);
	
	 
				}	
		} else {
			$object->setProperty('trace_'.$object->getProperty('id_item'),		$trace);
		}
	
	
	}
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');	
	$Std::Config::debugging_digikol->ShowOnDebug('<br> ' . $object->getProperty('traces') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');
	$object->setProperty('precio_total',		$tarifa);
	$object->setProperty('descuento_ac',		$tarifa_bruta - $tarifa );
	$object->setProperty('precio_bruto_total',	$tarifa_bruta);
	$object->setProperty('cant',				1);
	$object->setProperty('precio_unitario',		$tarifa);
	$object->setProperty('id_regla',		$regla);
	$object->setProperty('trace_'.$object->getProperty('id_item'),		$trace);
	
}

sub CalculoMooringUnmooring{
	my $object 	= shift;
	my $reglaaux = shift;

	my $regla = $reglaaux->getProperty('id_regla');
	my $tarifa = 0.0;
	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	if ( !$buque->getProperty('id_buque') )
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
	if (!$object->getProperty('dias'))
		{
			if (!$object->getProperty('obj_fecha_desde'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha desde');
					return;
				}
			if (!$object->getProperty('obj_fecha_hasta'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha hasta');
					return;
				}

			my $fecha_desde=$object->getProperty('obj_fecha_desde');
			my $fecha_hasta=$object->getProperty('obj_fecha_hasta');

			$object->setProperty('dias', $fecha_hasta->restofecha($fecha_desde) + 1);
		}
	
	if (	($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'RAMALLO'}) 					||
			($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'ALVEAR'}) 					||
			($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'VILLA_CONSTITUCION'}) 		||
			($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'GENERAL_LAGOS'}) 			||
		    ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_2ND_CHANNEL'}) 	||
		    ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO'}) 				||
		    ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_NIDERA_NORTE'}) 	||
			($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_TIMBUES'}) 	
			
		  )
		{
			$tarifa = $object->getParametroPrecio('MOORING_AND_UNMOORING_UPRIVER') * $object->getProperty('cant_a_calcular');
		}
	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'ROSARIO'} )
	{
		if($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARROS_TPR'})
		{
			$Std::Config::debugging_digikol->ShowOnDebug(' *==Mooring TPR ==*' . $object->getParametroPrecio('MOORING_AND_UNMOORING_ARROS_TPR'));	
			$tarifa = $object->getParametroPrecio('MOORING_AND_UNMOORING_ARROS_TPR');
		}
		else
		{
			$tarifa = $object->getParametroPrecio('MOORING_AND_UNMOORING_UPRIVER') * $object->getProperty('cant_a_calcular');
		}	
	}

	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_NICOLAS'} )
		{
			if($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_SIDERAR'} ||
				$object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_CENTRAL_TERMICA'})
			{
				$tarifa = $object->getParametroPrecio('MOORING_AND_UNMOORING_UPRIVER') * $object->getProperty('cant_a_calcular');
			}else
			{
				$tarifa = $object->getParametroPrecio('MOORING_AND_UNMOORING_SNS') * $object->getProperty('cant_a_calcular');
			}
	    }
		elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'BAHIA_BLANCA'} )
		{
		
			my $mooring;
			my $unmooring;
		
			if ( $buque->getProperty('eslora') < 150 )
			{
				$object->setTrace('Eslora < 150 mooring--> ' .  $object->getParametroPrecio('MOORING_BHB_UPTO149') );
				$mooring = $object->getParametroPrecio('MOORING_BHB_UPTO149');
			} else 
			{
				$object->setTrace('Eslora >= 150 mooring--> ' .  $object->getParametroPrecio('MOORING_BHB_OVER149') );
				$mooring = $object->getParametroPrecio('MOORING_BHB_OVER149');
			}
		
			$object->setTrace('para las dos esloras: unmooring--> ' .  $object->getParametroPrecio('UNMOORING_BHB') );
			$unmooring = $object->getParametroPrecio('UNMOORING_BHB');
			
			$tarifa = $mooring + $unmooring;

		}
	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NECOCHEA'} )
		{
		
			$object->setTrace('Necochea  --> ' 			.  $object->getParametroPrecio('MOORING_AND_UNMOORING_NEC') );
			$object->setTrace('Lanchas amarre  --> ' 	.  $object->getParametroPrecio('LAUNCH_MOORING_PORT_NEC') );
			$object->setTrace('Eslora del buque  --> ' 	.   $buque->getProperty('eslora')  );
			$object->setTrace('Regla --> ' 	.   $regla );
			
			my $mooring_import = $object->getParametroPrecio('MOORING_AND_UNMOORING_NEC');
			
			if ( $buque->getProperty('eslora') <= 180 )
			{
				$object->setTrace('Eslora < 180 ' );
				if ( $regla == 2 )
				{ 	
						if( $buque->getProperty('eslora') eq 180)
							{$mooring_import = $object->getParametroPrecio('MORING_NEC_OVER180_NORDEN');}
						else
							{$mooring_import = $object->getParametroPrecio('MORING_NEC_UPTO180_NORDEN');}
				}			
				$tarifa = $mooring_import * $object->getProperty('cant_a_calcular') +  
											$object->getParametroPrecio('LAUNCH_MOORING_PORT_NEC');
			} else 
			{
				$object->setTrace('Eslora > 180 ');
				if ( $regla == 2 )
					{ 	$mooring_import = $object->getParametroPrecio('MORING_NEC_OVER180_NORDEN')};
				$tarifa = $mooring_import * $object->getProperty('cant_a_calcular') +  
											$object->getParametroPrecio('LAUNCH_MOORING_PORT_NEC') * 2;
			}
		}	
		elsif ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NUEVA_PALMIRA'})
		{

			if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_TGU'} ||
				$object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ONTUR'})
			{
				$tarifa = $object->getParametroPrecio('MOORING_AND_UNMOORING_NUEVA_PALMIRA');
				
			}elsif ( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_ANP'} )
			{
				my $adic_uso_muelle = ($object->getParametroPrecio('MOORING_AND_UNMOORING_URNVP_ANP_CHARGE_HS') * $object->getProperty('dias') * 24);
				$object->setTrace('adicional x uso de muelle ANP --> ' . $adic_uso_muelle );
				$tarifa = $object->getParametroPrecio('MOORING_AND_UNMOORING_NUEVA_PALMIRA') 	+ 
									$object->getParametroPrecio('MOORING_AND_UNMOORING_URNVP_ANP') 	+ 
									$adic_uso_muelle ;
			}
		}		
	
	else
		{
			$object->setError('No hay algoritmo de cálculo de Mooring / Unmooring.');
			return;
		}

	$object->setTrace('Tarifa de Mooring : ' . $tarifa );
	my $tarifa_bruta = $tarifa;
	my $query = Std::Query->new($object->{'CONEXION'});
	
	if (  ($regla ne 0) and  ($object->getProperty('id_terminal') != $Ope::Config::terminales->{'ARROS_TPR'}) )
	{
			my $v_valor =  $reglaaux->getProperty('valor1');
			if ($reglaaux->getProperty('valor1') )
			{	
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_SIDERAR'})
					{
						my  $txtconsulta = " SELECT valor1";
						$txtconsulta 	.= " FROM isa_ac_reglas_det
											 WHERE id_item = ". $Ope::Config::items_especiales->{'MOORING'} ."
											 AND id_regla = " . $regla . "
											 AND id_puerto = '" . $Ope::Config::puertos->{'ROSARIO'} . "'" ;

						my $query_rec       = $query->queryrecord($txtconsulta);
						$object->setTrace("VALOR  : " . $query_rec->{'valor1'} . ' <br>');

						if ($query_rec->{'valor1'} eq "")
						{
							$object->setError('No se encontró el Parámetro de Precio ');
						} else {
							$v_valor = $query_rec->{'valor1'};
						}

					}

					$tarifa = $v_valor;	
				}	
			elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa 			= $tarifa - ($tarifa * $v_valor/100);
				}
			} else {
				$regla = 0;
			}	
				
		}
		
		
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');	
	$Std::Config::debugging_digikol->ShowOnDebug('<br> ** MOORING AND UNMOORING ** <br> ' . $object->getProperty('traces') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');
	$object->setProperty('precio_total',		$tarifa);
	$object->setProperty('precio_bruto_total',	$tarifa_bruta);
	$object->setProperty('descuento_ac',		$tarifa_bruta - $tarifa);
	$object->setProperty('cant',				1);
	$object->setProperty('precio_unitario',		$tarifa);
	$object->setProperty('id_regla',	 		$regla);
}

# sub CalculoMooringUnmooring{
	# my $object 	= shift;

	# my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	# if ( $buque->getProperty('id_buque') eq 0)
		# {$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}

	# if (!$object->getProperty('maniobras'))
		# {
			# $object->setError('No se seteó el Número de maniobras para el cálculo de Moorigng / Unmooring.');
			# return;
		# }


	# my $vnrt = $buque->getProperty('tonel');

	# if (!$object->getProperty('id_puerto'))
		# {
			# $object->setError('No se seteó el Puerto para el cálculo de Mooring / Unmooring.');
			# return;
		# }

	# my $vnrt 	= $buque->getProperty('tonel');
	# my $tarifa	= 0;

	# # Calculo según el puerto
	# if ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'CAMPANA'})
		# {
			# $tarifa = 600 * $object->getProperty('maniobras');
		# }
	# elsif (
			# ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'ROSARIO'}) ||
		    # ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'PUNTA_ALVEAR'}) ||
		    # ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO'}) ||
		    # ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'RAMALLO'})
		  # )
		# {
			 # my $fecha_mooring	= Std::Fecha->new($object->getProperty('fecha'));
			 # my $hora_mooring	= Std::Hora->new($object->getProperty('hora'));

			 # if (!($fecha_mooring->esValida()))
			 	# {
					# $object->setError('La fecha de mooring / unmooring no es válida.');
					# return;
			 	# }

			# my $tarifabase		=342;
			# my $porc_surcharge	=0;

			 # if (($fecha_mooring->getdiadelasemana() == 0) || ($fecha_mooring->esferiado()))
			 	# {$porc_surcharge = 1;}
			 # elsif (($fecha_mooring->getdiadelasemana() == 6) && ($hora_mooring->gethora() > 13))
			 	# {$porc_surcharge = 1;}
			 # elsif (($hora_mooring->gethora < 7) || ($hora_mooring->gethora() > 19))
			 	# {$porc_surcharge = 0.5;}

			# $tarifa = $tarifabase + $tarifabase * $porc_surcharge;
		# }
	# else
		# {
			# $object->setError('No hay algoritmo de cálculo de Mooring / Unmooring.');
			# return;
		# }

	# $object->setProperty('precio_total',	$tarifa);
	# $object->setProperty('cant',			1);
	# $object->setProperty('precio_unitario',	$tarifa);
# }

sub CalculoTowages{
	my $object 		= shift;
	my $reglaaux	= shift;
	my $tipo_tow	= shift; # ENTRANCE / SAILING / MOVEMENT

	my $regla	= $reglaaux->getProperty('id_regla');
	my $operacionaux;
	my $buque		= Ope::Buque->new($object->getProperty('CONEXION'),$object->getProperty('id_buque'));
	my $cant_remolques = 1;

	
	if ( !$buque->getProperty('id_buque'))
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}

	my $vnrt = $buque->getProperty('tonel');
	my $tonel = $buque->getProperty('tonel_bruto');		

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $arrival_draft = 0.00;
	my $sailing_draft = 0.00;					  
	
	if (!$object->getProperty('id_operacion'))
	{
		$arrival_draft = $object->getProperty('arrival_draft');
		$sailing_draft = $object->getProperty('sailing_draft');												 
	}else{
		$operacionaux		= Ope::Operacion->new($object->getProperty('CONEXION'),$object->getProperty('id_operacion'));
		my $paradaaux 		=	$operacionaux->GetDatosParada('', $object->getProperty('parada') );
		$arrival_draft		= $paradaaux->{'arrival_draft'};
		$sailing_draft		= $paradaaux->{'sailing_draft'};			  
	}

	if (!$object->getProperty('id_puerto'))
		{
			$object->setError('No se seteó el puerto para el cálculo de Towages.');
			return;
		}

	my $coeficiente_fiscal	= $buque->getProperty('coeficiente_fiscal');
	$object->setTrace('Remolcadores CF: ' . $buque->getProperty('coeficiente_fiscal') );
	my $eslora				= $buque->getProperty('eslora');
	## agrego dwt para calculos de COFCO
	my $dwt					= $buque->getProperty('dwt');
	my $tarifa				= 0;
	


	# Calculo según el puerto
	 if ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_NICOLAS'})
	{
		if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_ELEVADOR'} ||
				$object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_PUERTO_NUEVO'} ||
				$object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_CENTRAL_TERMICA'})
		{
			if($eslora >= 200)
			{
				$cant_remolques = 2;
			} 
			elsif ( $arrival_draft >= 29.53 || $sailing_draft >= 29.53 )
			{
				if ( $arrival_draft >= 29.53 && $sailing_draft >= 29.53 )
					{ $cant_remolques = 2;	} 
				else { $cant_remolques = 1;}	
			}
			else	{$cant_remolques = 0;}
			
			my $tarifa_sn = 0.0;
			
			# cambia la tarifa para COFCO - 13/04/23
			# if ( $regla == 1)
				 # {$tarifa_sn = $object->getParametroPrecio('TOW_ASSISTANCE_SANNICOLAS_COFCO');}
			# else {$tarifa_sn = $object->getParametroPrecio('TOW_ASSISTANCE_SANNICOLAS'); }
			
			$tarifa_sn = $object->getParametroPrecio('TOW_ASSISTANCE_SANNICOLAS'); 
			
			$tarifa = $tarifa_sn * $cant_remolques;
					
		} elsif ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_SIDERAR'})
			{	$tarifa = 0; }
	}		
	elsif ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'CAMPANA'})
	{
			my $tarifabase=0;
		 	if (($tipo_tow eq "ENTRANCE") || ($tipo_tow eq "SAILING"))
		 		{
					if ($coeficiente_fiscal <= 29)
						{$tarifabase=44.22;}
					elsif (($coeficiente_fiscal > 29) && ($coeficiente_fiscal <= 120))
						{$tarifabase=46.86;}
					else
						{$tarifabase=23.10;}
		 		}
		 	elsif ($tipo_tow eq "MOVEMENT")
		 		{
					if ($coeficiente_fiscal <= 29)
						{$tarifabase=36.30;}
					elsif (($coeficiente_fiscal > 29) && ($coeficiente_fiscal <= 120))
						{$tarifabase=38.41;}
					else
						{$tarifabase=18.74;}
		 		}
		 	else
				{
					$object->setError('El tipo de Remolque es inválido.');
					return;
				}

			 my $porc_surcharge = 0;

			 my $fecha_remolque	= Std::Fecha->new($object->getProperty('fecha'));
			 my $hora_remolque	= Std::Hora->new($object->getProperty('hora'));

			 if (!($fecha_remolque->esValida()))
			 	{
					$object->setError('La fecha del Remolque es inválido.');
					return;
			 	}

			 if (($fecha_remolque->getdiadelasemana() == 0) || ($fecha_remolque->esferiado()))
			 	{$porc_surcharge = 0.3;}

			 if (($hora_remolque->gethora < 7) || ($hora_remolque->gethora() > 19))
			 	{$porc_surcharge = 0.3;}

			 if (($fecha_remolque->getdiadelasemana() == 6)  && ($hora_remolque->gethora() > 17))
			 	{$porc_surcharge = 0.3;}

			$tarifa = $tarifabase + $tarifabase * $porc_surcharge;
		}
	
	elsif ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NECOCHEA'})
		{
			
			$object->setTrace('Towage Assistance NECOCHEA ..Eslora : ' . $eslora );
			### Se volvió a habilitar la regla cofco 05-02-2024
			if ($regla == 1){
				$object->setTrace('Towage Assistance NECOCHEA ..DWT : ' . $dwt );
				# if ( $eslora <=150 )
					# {$tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_UPTO150_COFCO');}
				# elsif ( ($eslora >150) && ($eslora <=180) )	
					# {$tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_151_180_COFCO');}
				# elsif ( ($eslora >180) && ($eslora <=200) )	
					# {$tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_181_200_COFCO');}
				# elsif ( ($eslora >200)  )	
					# {$tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_OVER200_COFCO');}	
				if ( !$dwt)	
					{$tarifa = 1;}
				elsif ( $dwt <=55000)
					{$tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_DWT_NEC_00_55000_COFCO');}
				elsif ( $dwt > 55001 )	
					{$tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_DWT_NEC_55001_350000_COFCO');}	
			} 
			else{
				$object->setTrace('Towage Assistance NECOCHEA ..Eslora : ' . $eslora );
				my $tw_asis150 		= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_UPTO150');
				my $tw_asis151_180 	= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_151_180');
				my $tw_asis181_200 	= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_181_200');
				my $tw_asis_over200 = $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_OVER200');
				
				if ( $regla eq 97 ) #### Regla Dreyfus --- Agregado x MQ - 13092024
				{
					$tw_asis150 		= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_UPTO150_DREYFUS');
					$tw_asis151_180 	= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_151_180_DREYFUS');
					$tw_asis181_200 	= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_181_200_DREYFUS');
					$tw_asis_over200 	= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_OVER200_DREYFUS');
				}elsif( $regla eq 45 ) #### Regla OLDENDORFF --- Agregado x MQ - 19112024
				{
					$tw_asis150 		= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_UPTO180_OLDENDORFF');
					$tw_asis151_180 	= $tw_asis150;
					$tw_asis181_200 	= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_NEC_OVER180_OLDENDORFF');
					$tw_asis_over200 	= $tw_asis181_200;
				}

				if ( $eslora <=150 )
					{$tarifa = $tw_asis150;}
				elsif ( ($eslora >150) && ($eslora <=180) )	
					{$tarifa = $tw_asis151_180;}
				elsif ( ($eslora >180) && ($eslora <=200) )	
					{$tarifa = $tw_asis181_200;}
			elsif ( ($eslora >200)  )	
					{$tarifa = $tw_asis_over200;}	
			} 
	
			$object->setTrace('Tarifa de referencia x remolcador : ' . $tarifa );	
				
			$tarifa = $tarifa * 4;

	}
	
	elsif ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'BAHIA_BLANCA'})
	{
		my $tow_asist = 0.00;

		## se habilita la regla cofco - 05-02-2024
			
		my $pm_140 	   = $object->getParametroPrecio('TOW_ASSISTANCE_BB_UPTO140');
		my $pm_141_150 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_141_150');
		my $pm_151_160 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_151_160');
		my $pm_161_170 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_161_170');
		my $pm_171_180 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_171_180');
		my $pm_181_190 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_181_190');
		my $pm_191_200 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_191_200');
		my $pm_201_210 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_201_210');
		my $pm_211_220 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_211_220');
		my $pm_221_230 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_221_230');
		my $pm_231_240 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_231_240');
		my $pm_241_250 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_241_250');
		my $pm_251_260 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_251_260');
		my $pm_261_270 = $object->getParametroPrecio('TOW_ASSISTANCE_BB_261_270');
		
		if ($regla == 1)
		{
			 $Std::Config::debugging_digikol->ShowOnDebug(' REGLA COFCO -> '  . $regla . ' <br>');
			 my $pm_55000 	= $object->getParametroPrecio('TOW_ASSISTANCE_BB_DWT_00_55000_COFCO');
			 my $pm_gt55001   = $object->getParametroPrecio('TOW_ASSISTANCE_BB_DWT_55001_350000_COFCO');
			
				
			if (!$dwt)
				{$tow_asist = 1;}
			elsif ($dwt <= 55000)
				{$tow_asist = $pm_55000;}
			elsif ($dwt > 55001)
				{$tow_asist = $pm_gt55001;}
		} elsif ( $regla eq 97 )  #### Regla Dreyfus
		{
			$Std::Config::debugging_digikol->ShowOnDebug(' REGLA DREYFUS -> '  . $regla . ' <br>');
			 my $pm_upto150 	= $object->getParametroPrecio('TOW_ASSISTANCE_BB_UPTO150_DREYFUS');
			 my $pm_151_180   	= $object->getParametroPrecio('TOW_ASSISTANCE_BB_151_180_DREYFUS');
			 my $pm_181_200   	= $object->getParametroPrecio('TOW_ASSISTANCE_BB_181_200_DREYFUS');
			 my $pm_over200   	= $object->getParametroPrecio('TOW_ASSISTANCE_BB_OVER200_DREYFUS');
			 
			 if ( $eslora <=150 )
				{$tow_asist = $pm_upto150;}
			 elsif (($eslora > 150) && ($eslora <= 180))
				 {$tow_asist = $pm_151_180;}
			 elsif (($eslora > 181) && ($eslora <= 200))
				 {$tow_asist = $pm_181_200;}
			 elsif ($eslora > 200)
				{$tow_asist = $pm_over200;}

		}elsif( $regla eq 45 ) #### Regla OLDENDORFF --- Agregado x MQ - 19112024
		{
			my	$pm_upto180 	= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_BB_UPTO180_OLDENDORFF');
			my	$pm_over280 	= $object->getParametroPrecio('TOW_ASSISTANCE_LOA_BB_OVER180_OLDENDORFF');
			
					
			if ( $eslora <=180)
				{$tow_asist = $pm_upto180;}
			elsif ($eslora > 180)
				{$tow_asist = $pm_over280;}		
		}
		else 
		{
			 if ($eslora <= 140)
				 {$tow_asist = $pm_140;}
			 elsif (($eslora > 140) && ($eslora <= 150))
				 {$tow_asist = $pm_141_150;}
			 elsif (($eslora > 150) && ($eslora <= 160))
				 {$tow_asist = $pm_151_160;}
			 elsif (($eslora > 160) && ($eslora <= 170))
				 {$tow_asist = $pm_161_170;}
			 elsif (($eslora > 170) && ($eslora <= 180))
				 {$tow_asist = $pm_171_180;}
			 elsif (($eslora > 180) && ($eslora <= 190))
				 {$tow_asist = $pm_181_190;}
			 elsif (($eslora > 190) && ($eslora <= 200))
				 {$tow_asist = $pm_191_200;}
			 elsif (($eslora > 200) && ($eslora <= 210))
				 {$tow_asist = $pm_201_210;}
			 elsif (($eslora > 210) && ($eslora <= 220))
				 {$tow_asist = $pm_211_220;}	
			 elsif (($eslora > 220) && ($eslora <= 230))
				 {$tow_asist = $pm_221_230;}
			 elsif (($eslora > 230) && ($eslora <= 240))
				 {$tow_asist = $pm_231_240;}
			 elsif (($eslora > 240) && ($eslora <= 250))
				 {$tow_asist = $pm_241_250;}
			 elsif (($eslora > 250) && ($eslora <= 260))
				 {$tow_asist = $pm_251_260;}	
			 else
				 {$tow_asist = $pm_261_270;}
		}	
		$object->setTrace('Towage Assistance BB..' . $tow_asist );
		
		my $tarifa_in = $tow_asist * 2;
		my $tarifa_out = 0.0;
		$object->setTrace('Towage IN..' . $tarifa_in );

		if( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARBHB_GALVAN'} ||
			$object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARBHB_DREYFUS'} ||
			$object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARBHB_OMHSA'} ||
			$object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARBHB_MEGA'} 
		  )
		{
				$tarifa_out = $tow_asist * 2;
				
				$Std::Config::debugging_digikol->ShowOnDebug('aca esta tow asist ->' . $tow_asist);
				$Std::Config::debugging_digikol->ShowOnDebug('aca esta tarifa in ->' . $tarifa_in);
				$Std::Config::debugging_digikol->ShowOnDebug('aca esta tarifa out ->' . $tarifa_out);	
		}
		elsif ($eslora > 225)
		{
			$tarifa_out = $tow_asist * 2;
		} else {
			$tarifa_out = $tow_asist * 1;
		}
		$object->setTrace('Towage OUT..' . $tarifa_out );
			
		$tarifa = $tarifa_in + $tarifa_out;
  } 
	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NUEVA_PALMIRA'} )
				{
					 $cant_remolques = 2;
					 if ($tonel <= 15000)
					 {$tarifa = $object->getParametroPrecio('GRT_HASTA_15000_NVP') * $cant_remolques}
					 elsif (($tonel > 15000) && ($tonel <= 20000))
					 {$tarifa = $object->getParametroPrecio('GRT_15001_A_20000_NVP') * $cant_remolques}
					elsif (($tonel > 20000) && ($tonel <= 25000))
					 {$tarifa = $object->getParametroPrecio('GRT_20001_A_25000_NVP') * $cant_remolques}
					 elsif (($tonel > 25000) && ($tonel <= 30000))
					 {$tarifa = $object->getParametroPrecio('GRT_25001_A_30000_NVP') * $cant_remolques}
					 elsif (($tonel > 30000) && ($tonel <= 35000))
					 {$tarifa = $object->getParametroPrecio('GRT_30001_A_35000_NVP') * $cant_remolques}
					 elsif (($tonel > 35000) && ($tonel <= 40000))
					 {$tarifa = $object->getParametroPrecio('GRT_35001_A_40000_NVP') * $cant_remolques}
					 elsif (($tonel > 40000) && ($tonel <= 50000))
					 {$tarifa = $object->getParametroPrecio('GRT_40001_A_50000_NVP') * $cant_remolques}
					 elsif (($tonel > 50000) && ($tonel <= 60000))
					 {$tarifa = $object->getParametroPrecio('GRT_50001_A_60000_NVP') * $cant_remolques}
					 elsif ($tonel > 60000)
					 {$tarifa = $object->getParametroPrecio('GRT_DESDE_60000_NVP') * $cant_remolques}


				}
	elsif ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'GENERAL_LAGOS'}){
		if ( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARGRL_DRY'} ) {
			$cant_remolques = 2;
			if ($regla == 1)
				 { $tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_UPRIVER_COFCO');}
			else 
				{$tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_UPRIVER');}
			$tarifa = $tarifa * $cant_remolques;
		}	
	}else
		{
			# Me fijo si este puerto requiere remolcadores.
			my $query      = Std::Query->new( $object->{'CONEXION'} );
			my $query_stmt = "";
			$query_stmt = "SELECT remolques_in, remolques_out ";
			$query_stmt .= " FROM isa_puertos ";
			$query_stmt .= " WHERE id_puerto = '" . $object->getProperty('id_puerto') . "' ";
			
			##$Std::Config::debugging_digikol->ShowOnDebug(' Puerto con remolque?? -> ' . $query_stmt . ' <br>');
			my $query_rec = $query->queryrecord($query_stmt);
			my $remolque_in  = $query_rec->{'remolques_in'};
			my $remolque_out = $query_rec->{'remolques_out'};
			#$Std::Config::debugging_digikol->ShowOnDebug(' Remolque IN -> '  . $remolque_in . ' <br>');
			#$Std::Config::debugging_digikol->ShowOnDebug(' Remolque OUT -> ' . $remolque_out . ' <br>');
			$object->setTrace('Remolques de entrada y salida: ' . $remolque_in . '-' . $remolque_out);
			if ( $remolque_in eq 'S' || $remolque_out eq 'S')
			{
				if ( ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_2ND_CHANNEL'} ||  
						$object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_NIDERA_NORTE'} ) && $eslora >= 160 )
				{
					## Necesita remolcador. Se toma el standard de upriver.
					if ($regla == 1)
						 { $tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_UPRIVER_COFCO');}
					else {$tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_UPRIVER');}
					
					if ( ($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_NIDERA_NORTE'}) ||
						($object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_LORENZO_2ND_CHANNEL'} && $eslora >= 230)	)
					{
						$cant_remolques = 2;
					
					}
					$tarifa = $tarifa * $cant_remolques;
					
				} 
				elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'VILLA_CONSTITUCION'})
				{
					$tarifa = $object->getParametroPrecio('TOW_ASSISTANCE_VCONSTITUCION');
					if ( $eslora < 190 )
						{ $cant_remolques = 2;} 
					else { $cant_remolques = 4;	}
					
					$tarifa = $tarifa* $cant_remolques;
				}
				
			}
		}
	$object->setTrace('tarifa towage :  ..' . $tarifa );	
	#### Analizo acuerdo comercial #####
		
	my $tarifa_bruta = $tarifa;
	
	if ( $regla ne 0 )
	{
		if ($reglaaux->getProperty('valor1'))
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa 			= $reglaaux->getProperty('valor1') * $cant_remolques;
		
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa 			= $tarifa - ($tarifa * $reglaaux->getProperty('valor1')/100);
				}
		} else {
				$regla = 0;
		}	
				
	}
		

	$object->setTrace('Valor Acuerdo Comercial --> : ' . $reglaaux->getProperty('valor1') . '<br>');
	$object->setTrace('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa . '<br>');
		
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> TRACE TOWAGES  <br> ' . $object->getProperty('traces') . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');


	if ($tarifa == 0)
	{
		$object->setProperty('precio_total',		0);
		$object->setProperty('descuento_ac',		0);
		$object->setProperty('precio_bruto_total',	0);
		$object->setProperty('cant',				0);
		$object->setProperty('precio_unitario',		0);
		$object->setProperty('id_regla',		0);
	}
	else
	{
		$object->setProperty('precio_total',		$tarifa);
		$object->setProperty('descuento_ac',		$tarifa_bruta - $tarifa);
		$object->setProperty('precio_bruto_total',	$tarifa_bruta);
		$object->setProperty('cant',			1);
		$object->setProperty('precio_unitario',		$tarifa);
		$object->setProperty('id_regla',	$regla);
	}
	
	
}

sub CalculoWatchmen{
	my $object 			= shift;
	my $reglaaux		= shift;
	
	
	my $regla					= $reglaaux->getProperty('id_regla');
	my $primer_parada_puerto	= 0;
	my $cantpuertos				= 0;
	my $primer_parada_puerto 	= 0;
	
	
	$object->setTrace('Calculo de Watchmen');	
	
	if (!$object->getProperty('dias'))
	{
			if (!$object->getProperty('obj_fecha_desde'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha desde');
					return;
				}
			if (!$object->getProperty('obj_fecha_hasta'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha hasta');
					return;
				}

				
		my $fecha_desde=$object->getProperty('obj_fecha_desde');
		my $fecha_hasta=$object->getProperty('obj_fecha_hasta');

		$object->setProperty('dias', $fecha_hasta->restofecha($fecha_desde) + 1);
		
		$object->setTrace('DIAS DEL PUERTO NUEVO--> ' 			.  $object->getProperty('dias'));
	}

	if (!$object->getProperty('id_puerto'))
		{
			$object->setError('No se seteó el puerto');
			return;
	}
	
	if (!$object->getProperty('tipo_carga'))
	{
			$object->setError('No se seteó el Tipo de carga');
			return;
	}
	
	my $obj_puerto = Ope::Puerto->new($object->{'CONEXION'},$object->getProperty('id_puerto'));
	
	if ( $object->getProperty('id_operacion'))
	{
	
		$Std::Config::debugging_digikol->ShowOnDebug('Costa del puerto nuevo : ' .  $obj_puerto->getProperty('costa') . ' <br>');
		if ( $obj_puerto->getProperty('costa') eq 'PAR')
		{
			##### Averiguo si ya se prestaron servicios de headclerk en upriver y se suman los días.
			### ME FIJO SI YA SE CALCULO EL HEADCLERK Y SACO LAS PARADAS YA CALCULADAS QUE SEAN SOBRE EL PARANA
			## Me fijo que ya no tenga cargado otro de los items especificados
			my  $txtconsulta = " SELECT iop.*, ip.costa, ioi.id_item ";
			$txtconsulta 	.= "   FROM isa_puertos ip, 
										isa_operaciones_puertos iop  
											LEFT JOIN isa_operaciones_items ioi 
													ON ( ioi.id_item = " .  $Ope::Config::items_especiales->{'WATCHMEN'}
													. " AND ioi.id_operacion = " . $object->getProperty('id_operacion')
													. " ) " ;
			$txtconsulta 	.= "  WHERE iop.id_operacion 	= " . $object->getProperty('id_operacion');
			##$txtconsulta 	.= "    AND ioi.id_item 		= " . $Ope::Config::items_especiales->{'HEADCLERK'};
			$txtconsulta 	.= "    AND iop.id_puerto  		=  ip.id_puerto " ;
			$txtconsulta 	.= "    AND ip.costa 			= 'PAR' " ;
			$txtconsulta 	.= "  ORDER BY iop.parada asc " ;
			$Std::Config::debugging_digikol->ShowOnDebug('PUERTOS PARANA  --> : ' . $txtconsulta . ' <br>');
			my $querypuertos	= Std::Query->new($object->{'CONEXION'});
			$querypuertos->querymultiple($txtconsulta);
			my $arregloopuertos	= $querypuertos->getfilas();		   
			$cantpuertos		= $querypuertos->getcantfilas();
			my $dias_en_puerto  = 0.00;
			my $flag			= 0;
			my $dias_gral		= 0;
			
			$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de puertos parana  : ' . $cantpuertos . ' <br>');
			if ( $cantpuertos > 0 ) 
			{
				for ( my $x_pu= 0; $x_pu<$cantpuertos; $x_pu++ )
				{
					if (!$flag)
					{ 	
						if ( $arregloopuertos->[$x_pu]{'id_item'})
						{ 
							$primer_parada_puerto = $arregloopuertos->[$x_pu]{'parada'};
							$object->setTrace('Seteo parada a sumar días --> ' . $primer_parada_puerto );
							$flag = 1;
						}	
						
					}
				
					my $obj_fecha_desde = Std::Fecha->new($arregloopuertos->[$x_pu]{'fecha_entrada_real'}, '%Y-%m-%d');
					my $obj_fecha_hasta = Std::Fecha->new($arregloopuertos->[$x_pu]{'fecha_salida_real'},  '%Y-%m-%d');
					$object->setTrace('Fecha Desde  --> ' . $obj_fecha_desde->getFecha('DB') );
					$object->setTrace('Fecha Hasta  --> ' . $obj_fecha_hasta->getFecha('DB') );
					my $dias_parada = ($obj_fecha_hasta->restofecha($obj_fecha_desde) + 1);
					$dias_en_puerto 	= $dias_en_puerto + $dias_parada;
					$Std::Config::debugging_digikol->ShowOnDebug('DIAS EN PUERTO : ' . $x_pu . ' --> ' 
											.  $obj_fecha_hasta->restofecha($obj_fecha_desde) + 1 . ' <br>');
				} ## FIN PUERTOS

				
				$object->setProperty('dias', $dias_en_puerto);
				$object->setTrace('DIAS EN PUERTO --> ' . $dias_en_puerto );
			}	
		} ### end if
	} ### end operacion
	
	my $importe = 0.00;
	if ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'BAHIA_BLANCA'} )
	{
		if ( $object->getProperty('tipo_carga') eq 'D' ) 
			{$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_DRY_BB');}
		elsif (  $object->getProperty('tipo_carga') eq 'L' ) 
			{$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_LIQUID_BB'); }
		elsif (  $object->getProperty('tipo_carga') eq 'F' ) 
			{$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_FERTILIZER_BB'); }
	} 
	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NECOCHEA'} )
	{
		if ( $object->getProperty('tipo_carga') eq 'D' ) 
			{$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_DRY_NEC');}
		elsif (  $object->getProperty('tipo_carga') eq 'L' ) 
			{$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_LIQUID_NEC'); }
		elsif (  $object->getProperty('tipo_carga') eq 'F' ) 
			{$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_FERTILIZER_NEC'); }
	}		
	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NUEVA_PALMIRA'} )
	{
		if ( $object->getProperty('id_terminal') == $Ope::Config::terminales->{'URNVP_TGU'}  ) 
			{
				$Std::Config::debugging_digikol->ShowOnDebug('Terminal TGU : ' . $object->getParametroPrecio('PRECIO_WATCHMEN_URNVP_TGU') . ' <br>');
			$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_URNVP_TGU');}
		else
			{$importe = 0; }
	} else 
	{
		if ( $object->getProperty('tipo_carga') eq 'D' ) 
			{$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_DRY_UPRIVER');}
		elsif (  $object->getProperty('tipo_carga') eq 'L' ) 
			{$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_LIQUID_UPRIVER'); }
		elsif (  $object->getProperty('tipo_carga') eq 'F' ) 
			{$importe = $object->getParametroPrecio('PRECIO_WATCHMEN_FERTILIZER_UPRIVER'); }

	}
	
	$object->setTrace('Importe diario --> ' .  $importe);
	$object->setTrace('DIAS --> ' 			.  $object->getProperty('dias'));
	my $tarifa = $importe * $object->getProperty('dias');
	
	$object->setTrace('tarifa watchmen :  ..' . $tarifa );	
	#### Analizo acuerdo comercial #####
		
	my $tarifa_bruta = $tarifa;
	
	if ( $regla ne 0 )
	{
		if ($reglaaux->getProperty('valor1'))
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa 			= $reglaaux->getProperty('valor1') *  $object->getProperty('dias') ;
		
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa 			= $tarifa - ($tarifa * $reglaaux->getProperty('valor1')/100);
				}
		} else {
				$regla = 0;
		}	
				
	}

	
	
	if ( ($obj_puerto->getProperty('costa') eq 'PAR') && ($object->getProperty('id_operacion')) && ($primer_parada_puerto))
	{
		### si hay otros puertos, tomo la parada 1 y le agrego las horas del headclerk
		##cargo los días a la primera parada.
			my $operacionaux = Ope::Operacion->new($object->{'CONEXION'}, $object->getProperty('id_operacion'));
			$Std::Config::debugging_digikol->ShowOnDebug('Parada a Actualizar  : ' . $primer_parada_puerto . ' <br>');
			if ( $operacionaux->getProperty('id_estado_actual') eq 'BO')
			{
				my $descuento	= $tarifa_bruta - $tarifa;
				my $txtconsulta  = " UPDATE isa_operaciones_items
										SET precio_unitario_cotiz 	= " .  $tarifa . ", 
											precio_total_cotiz		= " .  $tarifa . ",
											precio_unitario_real	= " .  $tarifa . ",
											precio_total_real		= " .  $tarifa . ",
											fecha_fin_prestacion	= DATEADD(day," . 
																	 $object->getProperty('dias') .
																	 ", fecha_inicio_prestacion), 
											descuento_ac			= " . $descuento . " ,
											precio_bruto_total		= " . $tarifa_bruta . "
									  WHERE id_operacion 	= " . $object->getProperty('id_operacion');
					$txtconsulta .= " 	AND id_item		= " . $Ope::Config::items_especiales->{'WATCHMEN'};
					$txtconsulta .= " 	AND parada		= " . $primer_parada_puerto;
				my $query	= Std::Query->new($object->{'CONEXION'});
				$Std::Config::debugging_digikol->ShowOnDebug('Actualizo el item de watchmen : ' . $txtconsulta . ' <br>');
				$query->ejecuta($txtconsulta);	
				
				$Std::Config::debugging_digikol->ShowOnDebug('Actualice!!!!! <br>');
				
				$object->setProperty('precio_total',		0);
				$object->setProperty('descuento_ac',		0);
				$object->setProperty('precio_bruto_total',	0);
				$object->setProperty('cant',				0);
				$object->setProperty('precio_unitario',		0);
				$object->setProperty('id_regla',		0);
				
			}
	} 
	else 
	{
	
		if ($tarifa == 0)
		{
			$object->setProperty('precio_total',		0);
			$object->setProperty('descuento_ac',		0);
			$object->setProperty('precio_bruto_total',	0);
			$object->setProperty('cant',				0);
			$object->setProperty('precio_unitario',		0);
			$object->setProperty('id_regla',		0);
		}
		else
		{
			$object->setProperty('precio_total',		$tarifa);
			$object->setProperty('descuento_ac',		$tarifa_bruta - $tarifa);
			$object->setProperty('precio_bruto_total',	$tarifa_bruta);
			$object->setProperty('cant',			1);
			$object->setProperty('precio_unitario',		$tarifa);
			$object->setProperty('id_regla',	$regla);
		}
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Valor Acuerdo Comercial --> : ' . $reglaaux->getProperty('valor1') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa . '<br>');
		
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> TRACE WATCHMEN  <br> ' . $object->getProperty('traces') . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');
	
}

sub CalculoHeadClerk{
	my $object 			= shift;
	my $reglaaux		= shift;
	
	
	my $regla					= $reglaaux->getProperty('id_regla');
	my $primer_parada_puerto	= 0;
	my $cantpuertos				= 0;
		
	
	$object->setTrace('CALCULO HEADCLERK');	
	
	if (!$object->getProperty('dias'))
	{
			if (!$object->getProperty('obj_fecha_desde'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha desde');
					return;
				}
			if (!$object->getProperty('obj_fecha_hasta'))
				{
					$object->setError('No se seteó el parámetro de días o en su defecto la fecha hasta');
					return;
				}

				
		my $fecha_desde=$object->getProperty('obj_fecha_desde');
		my $fecha_hasta=$object->getProperty('obj_fecha_hasta');

		$object->setProperty('dias', $fecha_hasta->restofecha($fecha_desde) + 1);
		
		$object->setTrace('DIAS DEL PUERTO NUEVO--> ' 			.  $object->getProperty('dias'));
	}

	if (!$object->getProperty('id_puerto'))
		{
			$object->setError('No se seteó el puerto');
			return;
	}
	
	if (!$object->getProperty('tipo_carga'))
	{
			$object->setError('No se seteó el Tipo de carga');
			return;
	}
	
	my $obj_puerto = Ope::Puerto->new($object->{'CONEXION'},$object->getProperty('id_puerto'));
	
	if ( $object->getProperty('id_operacion'))
	{
	
		$Std::Config::debugging_digikol->ShowOnDebug('Costa del puerto nuevo : ' .  $obj_puerto->getProperty('costa') . ' <br>');
		if ( $obj_puerto->getProperty('costa') eq 'PAR')
		{
			##### Averiguo si ya se prestaron servicios de headclerk en upriver y se suman los días.
			### ME FIJO SI YA SE CALCULO EL HEADCLERK Y SACO LAS PARADAS YA CALCULADAS QUE SEAN SOBRE EL PARANA
			## Me fijo que ya no tenga cargado otro de los items especificados
			my  $txtconsulta = " SELECT iop.*, ip.costa, ioi.id_item ";
			$txtconsulta 	.= "   FROM isa_puertos ip, 
										isa_operaciones_puertos iop  
											LEFT JOIN isa_operaciones_items ioi 
													ON ( ioi.id_item = " .  $Ope::Config::items_especiales->{'HEADCLERK'}
													. " AND ioi.id_operacion = " . $object->getProperty('id_operacion')
													. " ) " ;
			$txtconsulta 	.= "  WHERE iop.id_operacion 	= " . $object->getProperty('id_operacion');
			##$txtconsulta 	.= "    AND ioi.id_item 		= " . $Ope::Config::items_especiales->{'HEADCLERK'};
			$txtconsulta 	.= "    AND iop.id_puerto  		=  ip.id_puerto " ;
			$txtconsulta 	.= "    AND ip.costa 			= 'PAR' " ;
			$txtconsulta 	.= "  ORDER BY iop.parada asc " ;
			$Std::Config::debugging_digikol->ShowOnDebug('PUERTOS PARANA  --> : ' . $txtconsulta . ' <br>');
			my $querypuertos	= Std::Query->new($object->{'CONEXION'});
			$querypuertos->querymultiple($txtconsulta);
			my $arregloopuertos	= $querypuertos->getfilas();		   
			$cantpuertos		= $querypuertos->getcantfilas();
			my $dias_en_puerto  = 0.00;
			my $flag			= 0;
			my $dias_gral		= 0;
			
			$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de puertos parana  : ' . $cantpuertos . ' <br>');
			if ( $cantpuertos > 0 ) 
			{
				for ( my $x_pu= 0; $x_pu<$cantpuertos; $x_pu++ )
				{
					if (!$flag)
					{ 	
						if ( $arregloopuertos->[$x_pu]{'id_item'})
						{ 
							$primer_parada_puerto = $arregloopuertos->[$x_pu]{'parada'};
							$object->setTrace('Seteo parada a sumar días --> ' . $primer_parada_puerto );
							$flag = 1;
						}	
						
					}
				
					my $obj_fecha_desde = Std::Fecha->new($arregloopuertos->[$x_pu]{'fecha_entrada_real'}, '%Y-%m-%d');
					my $obj_fecha_hasta = Std::Fecha->new($arregloopuertos->[$x_pu]{'fecha_salida_real'},  '%Y-%m-%d');
					$object->setTrace('Fecha Desde  --> ' . $obj_fecha_desde->getFecha('DB') );
					$object->setTrace('Fecha Hasta  --> ' . $obj_fecha_hasta->getFecha('DB') );
					my $dias_parada = ($obj_fecha_hasta->restofecha($obj_fecha_desde) + 1);
					$dias_en_puerto 	= $dias_en_puerto + $dias_parada;
					$Std::Config::debugging_digikol->ShowOnDebug('DIAS EN PUERTO : ' . $x_pu . ' --> ' 
											.  $obj_fecha_hasta->restofecha($obj_fecha_desde) + 1 . ' <br>');
				} ## FIN PUERTOS

				
				$object->setProperty('dias', $dias_en_puerto);
				$object->setTrace('DIAS EN PUERTO --> ' . $dias_en_puerto );
			}	
		} ### end if
	} ### end operacion
	
	my $importe = 0.00;
	if ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'BAHIA_BLANCA'} )
	{
			if ( $object->getProperty('tipo_carga') eq 'D' ) 
				{$importe = $object->getParametroPrecio('PRECIO_HEADCLERK_DRY_BB');}
			elsif (  $object->getProperty('tipo_carga') eq 'L' ) 
				{$importe = $object->getParametroPrecio('PRECIO_HEADCLERK_LIQUID_BB'); }
			elsif (  $object->getProperty('tipo_carga') eq 'F' ) 
				{$importe = $object->getParametroPrecio('PRECIO_HEADCLERK_FERTILIZER_BB'); }
	} 
	elsif ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'NECOCHEA'} )
	{
			if ( $object->getProperty('tipo_carga') eq 'D' ) 
				{$importe = $object->getParametroPrecio('PRECIO_HEADCLERK_DRY_NEC');}
			elsif (  $object->getProperty('tipo_carga') eq 'L' ) 
				{$importe = $object->getParametroPrecio('PRECIO_HEADCLERK_LIQUID_NEC'); }
			elsif (  $object->getProperty('tipo_carga') eq 'F' ) 
				{$importe = $object->getParametroPrecio('PRECIO_HEADCLERK_FERTILIZER_NEC'); }
	} else 
	{
			if ( $object->getProperty('tipo_carga') eq 'D' ) 
				{$importe = $object->getParametroPrecio('PRECIO_HEADCLERK_DRY_UPRIVER');}
			elsif (  $object->getProperty('tipo_carga') eq 'L' ) 
				{$importe = $object->getParametroPrecio('PRECIO_HEADCLERK_LIQUID_UPRIVER'); }
			elsif (  $object->getProperty('tipo_carga') eq 'F' ) 
				{$importe = $object->getParametroPrecio('PRECIO_HEADCLERK_FERTILIZER_UPRIVER'); }

	}
	if ( $object->getProperty('id_puerto') eq $Ope::Config::puertos->{'SAN_NICOLAS'} )
	{
		
		if ($object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_SIDERAR'}||
			$object->getProperty('id_terminal') == $Ope::Config::terminales->{'ARSNS_CENTRAL_TERMICA'})
		{
			$importe = 0.00;
		}
		
	}
		
	
	$object->setTrace('IMPORTE DIARIO --> ' .  $importe);
	$object->setTrace('DIAS TOTALES --> ' 	.  $object->getProperty('dias'));
	my $tarifa = $importe * $object->getProperty('dias');
	
	$object->setTrace('TARIFA HEADCLERK :  --> ' . $tarifa );	
	#### Analizo acuerdo comercial #####
		
	my $tarifa_bruta = $tarifa;
	
	if ( $regla ne 0 )
	{
		if ($reglaaux->getProperty('valor1'))
			{
				if( $reglaaux->getProperty('formula_calculo') eq 'UNI'  )
				{
					$tarifa 			= $reglaaux->getProperty('valor1') *  $object->getProperty('dias') ;
		
				}
				elsif (  $reglaaux->getProperty('formula_calculo') eq 'PORC')
				{
					$tarifa 			= $tarifa - ($tarifa * $reglaaux->getProperty('valor1')/100);
				}
		} else {
				$regla = 0;
		}	
				
	}

	
	
	if ( ($obj_puerto->getProperty('costa') eq 'PAR') && ($object->getProperty('id_operacion')) && ($primer_parada_puerto))
	{
		### si hay otros puertos, tomo la parada 1 y le agrego las horas del headclerk
		##cargo los días a la primera parada.
			my $operacionaux = Ope::Operacion->new($object->{'CONEXION'}, $object->getProperty('id_operacion'));
			### $Std::Config::debugging_digikol->ShowOnDebug('Parada a Actualizar  : ' . $primer_parada_puerto . ' <br>');
			if ( $operacionaux->getProperty('id_estado_actual') eq 'BO')
			{
				my $descuento	= $tarifa_bruta - $tarifa;
				my $txtconsulta  = " UPDATE isa_operaciones_items
										SET precio_unitario_cotiz 	= " .  $tarifa . ", 
											precio_total_cotiz		= " .  $tarifa . ",
											precio_unitario_real	= " .  $tarifa . ",
											precio_total_real		= " .  $tarifa . ",
											fecha_fin_prestacion	= DATEADD(day," . 
																	 $object->getProperty('dias') .
																	 ", fecha_inicio_prestacion), 
											descuento_ac			= " . $descuento . " ,
											precio_bruto_total		= " . $tarifa_bruta . "
									  WHERE id_operacion 	= " . $object->getProperty('id_operacion');
					$txtconsulta .= " 	AND id_item		= " . $Ope::Config::items_especiales->{'HEADCLERK'};
					$txtconsulta .= " 	AND parada		= " . $primer_parada_puerto;
				my $query	= Std::Query->new($object->{'CONEXION'});
				$Std::Config::debugging_digikol->ShowOnDebug('Actualizo el item de headclerck : ' . $txtconsulta . ' <br>');
				$query->ejecuta($txtconsulta);	
				
			}
	} 
	else 
	{
	
		if ($tarifa == 0)
		{
			$object->setProperty('precio_total',		0);
			$object->setProperty('descuento_ac',		0);
			$object->setProperty('precio_bruto_total',	0);
			$object->setProperty('cant',				0);
			$object->setProperty('precio_unitario',		0);
			$object->setProperty('id_regla',		0);
		}
		else
		{
			$object->setProperty('precio_total',		$tarifa);
			$object->setProperty('descuento_ac',		$tarifa_bruta - $tarifa);
			$object->setProperty('precio_bruto_total',	$tarifa_bruta);
			$object->setProperty('cant',			1);
			$object->setProperty('precio_unitario',		$tarifa);
			$object->setProperty('id_regla',	$regla);
		}
	}
	
	##$Std::Config::debugging_digikol->ShowOnDebug('Valor Acuerdo Comercial --> : ' . $reglaaux->getProperty('valor1') . '<br>');
	## $Std::Config::debugging_digikol->ShowOnDebug('TARIFA TOTAL CON ACUERDO --> : ' . $tarifa . '<br>');
		
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*');
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> TRACE HEADCLEARK  <br> ' . $object->getProperty('traces') . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' *========================================================================*<br>');
	
}


sub setError{
	my $object 		= shift;
	my $leyenda		= shift;

	my $txt_error=$object->getProperty('txt_errores');

	$txt_error.="<b>$leyenda</b><br>Parametros de cálculo recibido:<br>";

	foreach my $key (keys %$object) {
		$txt_error.=$key . ": " . $object->{$key} . "<br>";
	}

	$txt_error.="<br>";

	$object->setProperty('errores',1);
	$object->setProperty('txt_errores',$txt_error);
}

sub setTrace{
	my $object 		= shift;
	my $leyenda		= shift;
	my $clean 		= shift;				 

	my $txt_traces=$object->getProperty('traces');

	$txt_traces.= "\n" . $leyenda ;
 	##Si recibo el clean, borro los trace generados hasta el momento
	if ($clean){
		$txt_traces.= "";
	}

	$object->setProperty('traces',$txt_traces);
}

sub getParametroPrecio{
	my $object 			= shift;
	my $id_parametro	= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "SELECT * ";
	$query_stmt .= " FROM isa_param_precios";
	$query_stmt .= " WHERE id_parametro = '" . $id_parametro . "' ";

	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	if ($query_rec->{'valor'} eq "")
		{
			$object->setError('No se encontró el Parámetro de Precio: ' . $id_parametro);
			return;
		}

	return $query_rec->{'valor'};
}

1;