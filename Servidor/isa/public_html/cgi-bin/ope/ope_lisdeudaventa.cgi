#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::OC;
use Tango::Factura;
use Tango::NC;
use Tango::Recibo;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Buque;
use Ope::Sucursal;
use Tango::Preliquidacion;
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;
use Std::HTMLObject;
use Pag::Config;
use File::Copy;
use Number::Format;


my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisdeudaventa";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");


if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $varonload = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
 $Std::Config::debugging_digikol->ShowOnDebug('Accion: ' . $action . '<br>');
 
&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "filtros")
	{
			my $tempform = Std::Template->new();
			
			
			$tempform->setruta($Ope::Config::formlisdeudavta1);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			#====Fecha de referencia
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_referencia');
			$campoaux->setproperty('value',$forminput->getfield('fecha_referencia'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_referencia'}	= $campoaux->gethtml();
			
		
						
			my $v_salida	= &armocombosalida('cb_salida');
			$camposform->{'cb_salida'}= $v_salida->gethtml();
					

			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Consultar Deuda ');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgilisdeudaventa . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}		
	elsif ($action eq "listar")
		{		
			my $validaciones="";
			
			my $l_fecha			= $forminput->getfield('fecha_referencia');
			my $l_salida		= $forminput->getfield('cb_salida');
			
			my $fechaaux= Std::Fecha->new();
			my $v_fecha = 'getdate()';
			if ( $l_fecha )
			{
				$fechaaux= Std::Fecha->new($l_fecha);
				$v_fecha = "'" . $fechaaux->getFecha('DB') . "'";
				
			}	
			my $queryst="";
			$queryst.=" SELECT COD_CLIENT, " . $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ESTADO, importe_USD,
							N_COMP, T_COMP, RAZON_SOCI, COD_CLASIF, DESCRIP, Aging ";
			$queryst.=" FROM dbo.DeudaVentaISA (" . $v_fecha . ") ";
			$queryst.="  ORDER BY COD_CLIENT, FECHA_EMIS ";
			
			$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
			my $queryprovee	= Std::Query->new($conexionbd->conexion());
			$queryprovee->querymultiple($queryst);
			my $arregloproveedores		= $queryprovee->getfilas();		   
			my $cantproveedores			= $queryprovee->getcantfilas();
		
			( my $cantcomprobantes, my $resultado ) = &listoDeudaVenta($arregloproveedores, $cantproveedores, $l_salida, $l_fecha);
			if ( $cantcomprobantes eq 0 )
			{
					$pantalla = $resultado;
			} elsif ( $l_salida eq 'EX')
				{
					$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";

			}else{
				my $tempform = Std::Template->new();
				$tempform->setruta($Ope::Config::formlisdeudavta2);
				$tempform->setheaderhtml(0);
		
				my $camposform;
				$camposform->{'txt_errores'} 	= "";
				my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
				if ( !$l_fecha)
					{ $l_fecha = $obj_fecha->getFecha('DB');}
				$camposform->{'fecha'}			= $l_fecha;
				$camposform->{'tabla'}			= $resultado;

				my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton_volver\" value=\"Volver\" class=\"botonform\">";
			
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Volver');
				$camposform->{'boton'} 	=  $b_volver ;

				my $campoaux = Std::HTMLObject->new();
				$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
			}	
			
		}
	else
		{ $pantalla = "Acción Inválida";}
		
    #===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

		    	
	$mensaje->setusuario($usuario);
    $mensaje->settitulo('Deuda Módulo Ventas');
	$mensaje->setonload($varonload);
	$mensaje->setcuerpo($pantalla);
    $mensaje->mostrar();
   
    return 1;
}

sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;
	my $forminput		= shift;

	 $Std::Config::debugging_digikol->ShowOnDebug('FORMNAME: ' . $forminput->getfield('formname') . '<br>');
	my $txt_errores="";
	
	if ($nextaction eq "alta")
	{
	 $nextaction = 'alta';
	 return $action, $txt_errores;
	}elsif ($nextaction eq "listar")
		{
			if ( $forminput->getfield('tipocomp') eq 'PL' && $forminput->getfield('impresion') eq 'F' && $forminput->getfield('tipo_filtro') ne 'F'){
				$nextaction = 'filtrarops';
				return $nextaction, $txt_errores;
			}	
		}

   return $nextaction, $txt_errores;
}

sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'   ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}

sub listoDeudaVenta {
	
	my $arregloproveedores	= shift;
	my $cantproveedores		= shift;
	my $l_salida			= shift;
	my $l_fecha				= shift;
	
	
	my $fechaaux = Std::Fecha->new();
	$Std::Config::debugging_digikol->ShowOnDebug('listoDeudaVenta --> Cant: ' 	. $cantproveedores 		. ' <br>');
    my $listado_html	="";
	
	
	if ( $l_salida eq 'PT')
	{
		
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Nro. de Recibo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cod.Client');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna fecha
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','FechaEmis');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Total USDs
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tot_usds');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe U$S');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		
		#==== Header de la Columna N_COMP
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_ncomp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NroComprobante');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna T_COMP
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_t_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','TipoComp');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Razon social
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_razon_soci');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Razon Social');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna NroOpe
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_NroOperacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NroOpe');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Buque');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Aging
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_aging');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Aging');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	}	
	my $totalxprovee 	= 0.00;
	
	my $sumtotalxprovee	= 0.00;
	my $arreglo_listado;
	my $ind_prov		=0;
	
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantproveedores; $x_comprobantes++)
	{
	
		$sumtotalxprovee +=  $arregloproveedores->[$x_comprobantes]{'importe_USD'};				   
					
		if ( $l_salida eq 'EX' )
		{
				$arreglo_listado->[$ind_prov]{'COD_CLIENT'} 	= $arregloproveedores->[$x_comprobantes]{'COD_CLIENT'};
				$arreglo_listado->[$ind_prov]{'FECHA_EMIS'} 	= $arregloproveedores->[$x_comprobantes]{'FECHA_EMIS'};
				$arreglo_listado->[$ind_prov]{'ESTADO'}			= $arregloproveedores->[$x_comprobantes]{'ESTADO'};
				$arreglo_listado->[$ind_prov]{'importe_USD'}	= $arregloproveedores->[$x_comprobantes]{'importe_USD'};
				$arreglo_listado->[$ind_prov]{'N_COMP'}			= $arregloproveedores->[$x_comprobantes]{'N_COMP'};
				$arreglo_listado->[$ind_prov]{'T_COMP'}			= $arregloproveedores->[$x_comprobantes]{'T_COMP'};
				$arreglo_listado->[$ind_prov]{'RAZON_SOCI'}		= $arregloproveedores->[$x_comprobantes]{'RAZON_SOCI'};
				$arreglo_listado->[$ind_prov]{'COD_CLASIF'}		= $arregloproveedores->[$x_comprobantes]{'COD_CLASIF'};
				$arreglo_listado->[$ind_prov]{'BUQUE'}			= $arregloproveedores->[$x_comprobantes]{'DESCRIP'};
				$arreglo_listado->[$ind_prov]{'AGING'}			= $arregloproveedores->[$x_comprobantes]{'Aging'};
				
				$ind_prov++;
				
		} else
		{
				my $estilo = "";
				my $numero = Number::Format->new(	-thousands_sep   => '.',
											-decimal_point   => ','	,
											-decimal_fill	 => 1,
											-decimal_digits => 2);
				$listado_html .= "<tr>\n";
	    						
			
				#==== Detalle de la Columna Nro
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cod_client' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'COD_CLIENT'} );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				
				#==== Detalle de la Columna Fecha Emisión
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_emis_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaText);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'FECHA_EMIS'} );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Estado
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','estado_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaText);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'ESTADO'} );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				my $numero = Std::Numero->new($arregloproveedores->[$x_comprobantes]{'importe_USD'});
				my $content=$numero->FormatoNumero('MONEDA');
				#==== Detalle de la Columna importe_USD
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','menor30_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna N_COMP
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','ncomp_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaText);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'N_COMP'} );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna T_COMP
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tcomp_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaText);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'T_COMP'} );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna RazonSoci
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','razon_soci_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaText);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'RAZON_SOCI'} );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Cod Clasif
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','codclasif_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaText);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'COD_CLASIF'} );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Buque
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buque_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaText);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'DESCRIP'} );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Aging
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','aging_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaText);
				$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'Aging'} );
				my $atributos=undef; 
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
			}	
				
		
	}	
	
	if ($cantproveedores == 0)
	    {$listado_html = "No hay deuda pendiente en ventas.";}
    else
	{ 	
	 
		if ( $l_salida  eq 'EX' ) 
		{
			$listado_html = &imprimoListadoDeudaVenta($arreglo_listado, $ind_prov, $sumtotalxprovee , $l_fecha);
		}else{	
        
			$listado_html .= "<tr>\n";
			my $estilofoo	= "";
			
			my $numero = Number::Format->new(	-thousands_sep   => '.',
											-decimal_point   => ','	,
											-decimal_fill	 => 1,
											-decimal_digits => 2);
			#==== Detalle de la Columna codclient
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nomprovee_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', 'Total General');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna fechaemis
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fechaemis_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', '');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			#==== Detalle de la Columna estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', '');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
										
			if ( $sumtotalxprovee >= 0)
				{ $estilofoo = $Std::Theme::EstiloCeldaNumeroRojo;}
			else	
				{ $estilofoo = $Std::Theme::EstiloCeldaTituloNumero;}
			
			my $numero = Std::Numero->new($sumtotalxprovee);
			my $content=$numero->FormatoNumero('MONEDA');
			
			#==== Detalle de la Columna importeUSD
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importeUSD_fin');
			$tag->setproperty('clasecss', $estilofoo);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna ncomp
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','ncomp_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', '');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna tcomp
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tcomp_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', '');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna razonsoci
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','razonsoci_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', '');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna codclasif
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cod_clasif_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', '');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna buque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buque_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', '');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna aging
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','aging_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', '');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			$listado_html .= "</tr>\n";
			$listado_html .= "</table>\n";

		}
	}
	
	return ($cantproveedores, $listado_html) ;
}


sub imprimoListadoDeudaVenta() 
{
	my $arreglo_listado	= shift;
	my $cantprov 		= shift; 
	my $sumtotalxprovee = shift;
	my $l_fecha			= shift;

   
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "DeudaVenta_" . $$ . ".xlsx";
	
	open F_LOG, "> ../../log/DeudaVenta.log ";
	
	# Creo el Archivo Excel  
	   # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();
		
	$worksheet->set_paper(9);
	$worksheet->set_landscape(); 
	$worksheet->fit_to_pages( 1, 0 );
	$worksheet->set_margin_right(0);
	$worksheet->set_margin_left(0);
	##$worksheet->print_area( 'A:N' );
	
		
	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 15);
	$worksheet->set_column(1, 1, 12);
	$worksheet->set_column(2, 2, 8);
	$worksheet->set_column(3, 3, 18);
	$worksheet->set_column(4, 4, 16);
	$worksheet->set_column(5, 5, 8);
	$worksheet->set_column(6, 6, 60);
	$worksheet->set_column(7, 7, 12);
	$worksheet->set_column(8, 8, 30);
	$worksheet->set_column(9, 9, 30);
		
		
	# Agrego el Encabezado
	# Create a format for the column headings
	my $header = $workbook->add_format();
	$header->set_bold();
	$header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');
	
	# Create a format for the stock price
	my $f_price_head = $workbook->add_format();
	$f_price_head->set_bold();
	$f_price_head->set_size(12);
	$f_price_head->set_align('right');
	$f_price_head->set_num_format('#,##0.00');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
	# Create a format for the stock price
	my $f_price_head_red = $workbook->add_format();
	$f_price_head_red->set_bold();
	$f_price_head_red->set_size(12);
	$f_price_head_red->set_align('right');
	$f_price_head_red->set_num_format('#,##0.00');
	$f_price_head_red->set_border(2);
	$f_price_head_red->set_border_color('black');
	$f_price_head_red->set_bg_color('silver');
	$f_price_head_red->set_bg_color('red');
		
	# Create a format for the stock price
	my $f_text = $workbook->add_format();
	$f_text->set_size(12);
	$f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');
	
	# Create a format for the stock price
	my $f_text_red = $workbook->add_format();
	$f_text_red->set_size(12);
	$f_text_red->set_align('left');
	$f_text_red->set_border(1);
	$f_text_red->set_color('red');

	# Create a format for the stock price
	my $f_price_red = $workbook->add_format();
	$f_price_red->set_size(12);
	$f_price_red->set_align('right');
	$f_price_red->set_num_format('#,##0.00');
	$f_price_red->set_border(1);
	$f_price_red->set_border_color('black');
	$f_price_red->set_color('red');
	
	# Create a format for the stock price
	my $f_price = $workbook->add_format();
	$f_price->set_size(12);
	$f_price->set_align('right');
	$f_price->set_num_format('#,##0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

	 		
	# Create a format for the stock volume
	my $f_date = $workbook->add_format();
	$f_date->set_size(12);
	$f_date->set_align('left');
	$f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
		
		
	my $head_line = 3;
	
	my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
	if ( !$l_fecha)
		{ $l_fecha = $obj_fecha->getFecha('DB');}
	$worksheet->write($head_line, 0, 'FECHA REFERENCIA: '	, 	$header);
	$worksheet->write($head_line, 1,  $l_fecha	, 	$header);	

	$head_line = $head_line + 3;	
	
	$worksheet->write($head_line, 0, 'COD_CLIENT'	, 	$header);
	$worksheet->write($head_line, 1, 'FECHA_EMIS'	, 	$header);
	$worksheet->write($head_line, 2, 'ESTADO',			$header);
	$worksheet->write($head_line, 3, 'IMPORTE_USD',		$f_price_head);
	$worksheet->write($head_line, 4, 'N_COMP', 			$header);
	$worksheet->write($head_line, 5, 'T_COMP', 			$header);
	$worksheet->write($head_line, 6, 'RAZON SOCIAL', 	$header);
	$worksheet->write($head_line, 7, 'OPERACION', 		$header);
	$worksheet->write($head_line, 8, 'BUQUE', 			$header);
	$worksheet->write($head_line, 9, 'AGING', 			$header);
			

	my $rec_line = $head_line + 1;	
	my $format_text = ""; 
	my $format_price = "";
	
	for (my $x_operaciones=0; $x_operaciones < $cantprov; $x_operaciones++)
	{
		# Armo Linea
								
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'COD_CLIENT'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'FECHA_EMIS'} , 	$f_date);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'ESTADO'} , 		$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'importe_USD'},  $f_price); 
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'N_COMP'} , 		$f_text);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'T_COMP'} , 		$f_text);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'RAZON_SOCI'} , 	$f_text);
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'COD_CLASIF'} , 	$f_text);
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'BUQUE'} , 		$f_text);
		$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'AGING'} , 		$f_text);
		
		
			
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
	$rec_line += 1;
	
	my $format_price_head = "";    
	$worksheet->write($rec_line, 0, 'Total General ' , 	$header);
	$worksheet->write($rec_line, 1, ' ' , 	$header);
	$worksheet->write($rec_line, 2, ' ' , 	$header);
	if ( $sumtotalxprovee >= 0 )
		{ $format_price_head = $f_price_head_red;}
	else 	
		{ $format_price_head = $f_price_head;}
	$worksheet->write($rec_line, 3,	$sumtotalxprovee, 		$format_price_head);
	$worksheet->write($rec_line, 4, ' ' , 	$header);
	$worksheet->write($rec_line, 5, ' ' , 	$header);
	$worksheet->write($rec_line, 6, ' ' , 	$header);
	$worksheet->write($rec_line, 7, ' ' , 	$header);
	$worksheet->write($rec_line, 8, ' ' , 	$header);
	$worksheet->write($rec_line, 9, ' ' , 	$header);
	
	$rec_line += 1;
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución pag_lisdeudventa.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

}

sub armoEncabezadoPreliquidacionesExcel() {
	
	my $p_sep_campo     	= shift;
	my $p_sep_registro  	= shift;
	my $nro_ext_operacion	= shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=DetPreliqXOperacion.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . $p_sep_campo .  "Detalle de Comprobantes de preliquidaciones de la operación " . $nro_ext_operacion  . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Operacion"		        . $p_sep_campo ;
	$txt_encabezado .= "Preliquidación"	        . $p_sep_campo ;
    $txt_encabezado .= "Cliente"	            . $p_sep_campo ;
	$txt_encabezado .= "Comprobante"           	. $p_sep_campo ;
	$txt_encabezado .= "Item" 			     	. $p_sep_campo ;
	$txt_encabezado .= "Parada"           	    . $p_sep_campo ;
	$txt_encabezado .= "Proveedor"         	    . $p_sep_campo ;
	$txt_encabezado .= "Importe"           	    . $p_sep_campo ;
	
	return $txt_encabezado;		
}

sub armoDetallePreliquidaciones(){
    
    my $sep_campo           = shift;
	my $sep_registro        = shift;
	my $nro_ext_operacion   = shift;
    my $preliquidacion        = shift;
    my $nombre_cliente      = shift;
    my $tipo_comp           = shift;
    my $nro_comp 	        = shift;
	my $item	 	        = shift;
	my $parada	 	        = shift;
	my $provee	 	        = shift;
	my $importe 	        = shift;
    
    my $txt_detalle = "";

    my $numero = Std::Numero->new($importe);
    my $t_importe = $numero->FormatoNumero('decimal');    

	if ( $provee eq '&nbsp' ){
		$provee = "";
	}	
    
    $txt_detalle   .= $sep_registro;
    $txt_detalle	.= $nro_ext_operacion   . $sep_campo;
   	$txt_detalle	.= $preliquidacion      . $sep_campo;
   	$txt_detalle	.= $nombre_cliente      . $sep_campo;
   	$txt_detalle	.= $tipo_comp  . "." . $nro_comp         . $sep_campo;
   	$txt_detalle	.= $item	            . $sep_campo;
	$txt_detalle	.= $parada      	    . $sep_campo;
	$txt_detalle	.= $provee   	        . $sep_campo;
	$txt_detalle	.= $t_importe           . $sep_campo;
	
    return $txt_detalle;
    
}
	



sub armoComboFiltroProvee {
	my $combotipo= Std::ComboOpciones->new('cb_reclamo',''); 

	$combotipo->addopcion('CONRECL','En Reclamo');
	$combotipo->addopcion('SINRECL','Sin Reclamo');
	
	return $combotipo;
}

sub ArmoComboImpresion {
	my $combotipo= Std::ComboOpciones->new('impresion','S'); 

	$combotipo->addopcion('S','Standard');
	$combotipo->addopcion('F','Detallado');
	
	return $combotipo;
}

sub armoboton {
	my $txtdelboton = shift;
	my $accionespecial = shift;
	
	my $botoncompleto;
	
	if ($accionespecial eq 'BACK')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";}
	elsif ($accionespecial eq 'CLOSE')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";}
	else
		{$botoncompleto="<input type=\"submit\" name=\"boton\" value=\"$txtdelboton\" class=\"botonform\">";}
	
	return $botoncompleto;
}

sub armocombosucursal() { 
	my $sucur_def = shift;
	
	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst ="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_sucursales ";
	if ($sucur_def == '7')
	{
		$queryst.=" WHERE id_sucursal = '7'";
	}else{
		$queryst.=" WHERE id_sucursal IN ('7', '1')";
	}
	
	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('id_sucursal', '', '');

	##$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)

	 {
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_sucursal'}, 
							$arreglooperacion->[$x_operacion]{'nombre_sucursal'} );
	 }

	return $combotipo;
}


1;
